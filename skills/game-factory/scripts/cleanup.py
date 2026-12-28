#!/usr/bin/env python3
"""List leftover files of a game and delete the chosen ones. Listing changes nothing."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from scratch import configured_storage

CACHES = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".DS_Store", "Thumbs.db"}
# Settings, private notes and engine data. Ignored by Git is not the same as unused.
PROTECTED = {".git", ".gamefactory", ".godot", ".claude", ".codex", ".agents", ".vscode", ".idea", "node_modules", ".venv"}
PICTURES = {".png", ".jpg", ".jpeg", ".webp"}


def git(repo, *args, **more):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True, **more).stdout


def saved_blobs(repo):
    """Contents reachable from a branch, tag or remote, by size."""
    names = git(repo, "rev-list", "--objects", "--branches", "--tags", "--remotes")
    ids = b"\n".join(line.split(b" ")[0] for line in names.splitlines())
    sizes = {}
    for line in git(repo, "cat-file", "--batch-check=%(objecttype) %(objectname) %(objectsize)", input=ids).splitlines():
        kind, name, size = line.split()
        if kind == b"blob":
            sizes.setdefault(int(size), set()).add(name.decode())
    return sizes


def walk(path):
    """Files below a path without following links. A link counts as a file."""
    if path.is_symlink() or not path.is_dir():
        yield path
        return
    for folder, folders, files in os.walk(path):
        for name in files + [name for name in folders if (Path(folder) / name).is_symlink()]:
            yield Path(folder) / name


def measure(path):
    """Number of files, bytes, newest change, whether a Git repository lies inside, and all sizes."""
    files, size, newest, nested, sizes = 0, 0, 0, False, set()
    for file in walk(path):
        info = file.lstat()
        files, size, newest = files + 1, size + info.st_size, max(newest, info.st_mtime_ns)
        nested = nested or ".git" in file.relative_to(path).parts
        sizes.add(info.st_size)
    return [files, size, newest or path.lstat().st_mtime_ns], nested, sizes


def look(path):
    return measure(path)[0]


def all_saved(repo, path, blobs):
    """True if Git already holds the content of every file. Stops at the first other one."""
    found = False
    for file in walk(path):
        info = file.lstat()
        if file.is_symlink() or info.st_size not in blobs:
            return False
        name = git(repo, "hash-object", "--no-filters", "--", str(file.absolute())).decode().strip()
        if name not in blobs[info.st_size]:
            return False
        found = True
    return found


def used_paths():
    """Folders and files that running programs work in, hold open or name. None if unknown."""
    if not Path("/proc/self/cwd").exists():
        return None
    used = set()
    for process in Path("/proc").iterdir():
        if not process.name.isdigit() or int(process.name) in (os.getpid(), os.getppid()):
            continue
        try:
            used.add(os.readlink(process / "cwd"))
            used.update(part.decode(errors="ignore") for part in (process / "cmdline").read_bytes().split(b"\0")
                        if part.startswith(b"/"))
            used.update(os.readlink(handle) for handle in (process / "fd").iterdir())
        except OSError:
            continue
    return used


def in_use(path, used):
    path = str(path)
    return any(name == path or name.startswith(path + os.sep) for name in used or ())


def mentions(repo, path):
    """Tracked documents and private notes that name this file or folder."""
    if len(path.name) < 5:
        return []
    run = subprocess.run(["git", "-C", str(repo), "grep", "-l", "-F", "-e", path.name, "--", "*.md", "*.json", "*.txt"],
                         capture_output=True, text=True)
    found = run.stdout.split("\n")[:3] if run.returncode == 0 else []
    notes = repo / ".gamefactory"
    for file in sorted(notes.glob("*.md")) if notes.is_dir() else []:
        if path.name in file.read_text(encoding="utf-8", errors="ignore"):
            found.append(f".gamefactory/{file.name}")
    return [name for name in found if name][:3]


def candidates(repo, folders):
    """Everything outside Git that may be a leftover, as (path, kind)."""
    status = git(repo, "status", "--porcelain=v1", "-z", "--ignored=traditional", "--untracked-files=normal").decode(errors="surrogateescape")
    for entry in status.split("\0"):
        if entry[:3] in ("?? ", "!! "):
            path = repo / entry[3:].rstrip("/")
            if not PROTECTED & set(path.relative_to(repo).parts):
                yield path, "cache" if path.name in CACHES else "untracked" if entry[:2] == "??" else "ignored"
    trees = git(repo, "worktree", "list", "--porcelain").decode().split("\n\n")
    for tree in trees[1:]:
        lines = dict(line.partition(" ")[::2] for line in tree.splitlines())
        if lines.get("worktree") and Path(lines["worktree"]).is_dir():
            yield Path(lines["worktree"]), "worktree"
    known = {Path(line[9:]) for tree in trees for line in tree.splitlines() if line.startswith("worktree ")}
    for folder in folders:
        for path in sorted(folder.iterdir()) if folder.is_dir() else []:
            if path not in known:
                yield path, "work"


def survey(repo, folders):
    repo = Path(git(repo, "rev-parse", "--show-toplevel").decode().strip()).resolve()
    blobs, used = saved_blobs(repo), used_paths()
    head = git(repo, "rev-parse", "HEAD").decode().strip()
    yesterday = (datetime.now() - timedelta(days=1)).timestamp() * 1e9
    items, found = [], list(dict.fromkeys(candidates(repo, folders)))
    listed = {path for path, _ in found}
    found = [entry for entry in found if not listed & set(entry[0].parents)]  # skip parts of a listed folder
    with ThreadPoolExecutor(8) as pool:  # slow drives answer several requests at once
        measured = list(pool.map(lambda entry: measure(entry[0]), found))
    for (path, kind), ((files, size, newest), nested, sizes) in zip(found, measured):
        item = {"path": str(path), "kind": kind, "look": [files, size, newest], "files": files, "bytes": size,
                "changed": datetime.fromtimestamp(newest / 1e9).strftime("%Y-%m-%d"), "why": []}
        fresh = newest > yesterday
        if used is None:
            item["why"].append("running programs could not be checked")
        elif in_use(path, used):
            item.update(verdict="keep", why=["a running program uses it"])
            items.append(item)
            continue
        if kind == "cache":
            clear, reason = used is not None, "cache, comes back by itself"
        elif kind == "worktree":
            dirty = git(path, "status", "--porcelain")
            commit = git(path, "rev-parse", "HEAD").decode().strip()
            merged = subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", commit, head]).returncode == 0
            clear = False
            reason = ("working copy with unsaved changes" if dirty else "working copy, everything is merged" if merged
                      else "working copy with commits of its own")
        else:
            named = mentions(repo, path)
            saved = files > 0 and not nested and sizes <= blobs.keys() and all_saved(repo, path, blobs)
            if named and not saved and kind != "ignored":
                item.update(verdict="keep", why=["the project names it in " + ", ".join(named) + ", but Git does not have it"])
                items.append(item)
                continue
            clear = saved and not named and not fresh and used is not None
            reason = "same content is saved in Git" if saved else "exists only here"
            if nested:
                item["why"].append("contains a Git repository of its own")
            if named:
                item["why"].append("named in " + ", ".join(named))
        if fresh:
            item["why"].append("changed within a day")
        item.update(verdict="clear" if clear else "ask", why=[reason, *item["why"]])
        items.append(item)
    items.sort(key=lambda item: (item["verdict"], -item["bytes"]))
    for number, item in enumerate(items, 1):
        item["id"] = f"{item['verdict'][0]}{number}"
    return {"repo": str(repo), "folders": [str(folder) for folder in folders], "items": items}


def amount(size):
    for unit in ("B", "KB", "MB"):
        if size < 1000:
            return f"{size:.0f} {unit}"
        size /= 1000
    return f"{size:.1f} GB"


def choice_page(plan, title):
    """Input for decide.py. What only exists here is shown, never preselected."""
    options = []
    for item in plan["items"]:
        if item["verdict"] != "ask":
            continue
        pictures = []
        for file in walk(Path(item["path"])):
            if file.suffix.lower() in PICTURES and not file.is_symlink():
                pictures.append(str(file))
            if len(pictures) == 1:
                break
        options.append({"id": item["id"], "label": item["path"], "media": pictures,
                        "text": f"{amount(item['bytes'])}, {item['files']} files, {item['changed']}\n" + ". ".join(item["why"])})
    return {"title": title, "questions": [{"id": "delete", "kind": "many", "title": "Delete for good?", "options": options}]}


def remove(plan, wanted):
    """Delete chosen items if they are still what was listed."""
    by_id = {item["id"]: item for item in plan["items"]}
    repo, used, failed = Path(plan["repo"]), used_paths(), 0
    roots = [repo, *map(Path, plan["folders"])]
    for name in wanted:
        item = by_id.get(name)
        if not item:
            print(f"{name}: not in the list", file=sys.stderr)
            failed += 1
            continue
        path = Path(item["path"])
        try:
            if item["verdict"] == "keep" or in_use(path, used):
                raise ValueError("a running program uses it")
            if look(path) != item["look"]:
                raise ValueError("changed since it was listed")
            if item["kind"] == "worktree":
                git(repo, "worktree", "remove", str(path))  # Git refuses if anything is unsaved
            else:
                if not any(root in path.parents for root in roots) or path.parent.resolve() != path.parent:
                    raise ValueError("outside the listed folders")
                if repo in path.parents and git(repo, "ls-files", "--", str(path)):
                    raise ValueError("contains tracked files")
                shutil.rmtree(path) if path.is_dir() and not path.is_symlink() else path.unlink()
            print(f"{name}: deleted {path} ({amount(item['bytes'])})")
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(f"{name}: kept {path}: {error}", file=sys.stderr)
            failed += 1
    return failed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("list", help="write a plan, delete nothing")
    listing.add_argument("repo", type=Path)
    listing.add_argument("--game", help="name of the folder below work/ in the general storage")
    listing.add_argument("--folder", type=Path, action="append", default=[], help="another folder with working files")
    listing.add_argument("--plan", type=Path, required=True, help="where to write the plan")
    listing.add_argument("--page", type=Path, help="also write the open cases as input for decide.py")
    listing.add_argument("--title", default="Clean up")
    delete = commands.add_parser("delete", help="delete items of a plan")
    delete.add_argument("plan", type=Path)
    delete.add_argument("ids", nargs="+", help="ids from the plan, or clear for everything marked clear")
    args = parser.parse_args(argv)
    if args.command == "delete":
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
        wanted = []
        for name in args.ids:
            wanted += [item["id"] for item in plan["items"] if item["verdict"] == "clear"] if name == "clear" else [name]
        return 1 if remove(plan, wanted) else 0
    folders = [folder.resolve() for folder in args.folder]
    if args.game:
        storage = configured_storage()
        if not storage:
            raise SystemExit("No general storage is configured. Use --folder")
        folders.append((Path(storage) / "work" / args.game).resolve())
    plan = survey(args.repo, folders)
    args.plan.write_text(json.dumps(plan, indent=1), encoding="utf-8")
    if args.page:
        args.page.write_text(json.dumps(choice_page(plan, args.title), indent=1, ensure_ascii=False), encoding="utf-8")
    for verdict in ("clear", "ask", "keep"):
        part = [item for item in plan["items"] if item["verdict"] == verdict]
        print(f"{verdict}: {len(part)} items, {amount(sum(item['bytes'] for item in part))}")
        for item in part:
            print(f"  {item['id']:5} {amount(item['bytes']):>7}  {item['changed']}  {item['path']}  [{'. '.join(item['why'])}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
