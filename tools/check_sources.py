"""Show what changed in the outside sources since the version recorded in sources.json.

Reads only. Taking over a change is a separate, deliberate step, see docs/sources.md.
Exit code 0: every source was checked and stored copies are unchanged. New upstream
commits are news, not an error. Sources with status "linked" are only listed, not checked. 1: a stored copy differs. 2: a source was not checked.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SHOWN = 15
FIELDS = ("repository", "commit", "reviewed", "watch", "stored")


class NotChecked(Exception):
    pass


def git(repo, *args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        result = subprocess.run(["git", "-C", str(repo), *args], env=env, text=True,
                                capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        raise NotChecked("git " + args[0] + " took too long")
    if result.returncode:
        lines = result.stderr.strip().splitlines()
        raise NotChecked(lines[-1] if lines else "git " + args[0] + " failed")
    return result.stdout


def blob_id(path):
    data = os.readlink(path).encode() if path.is_symlink() else path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def stored_differences(repo, source, root):
    """Compare stored files with the recorded commit by their Git object IDs."""
    found = []
    for item in source["stored"]:
        upstream, local = item["upstream"], root / item["local"]
        expected = {}
        for row in git(repo, "ls-tree", "-rz", source["commit"], "--", upstream).split("\0"):
            if row:
                meta, name = row.split("\t", 1)
                expected[name[len(upstream):].lstrip("/")] = meta.split()[2]
        if not expected:
            raise NotChecked(upstream + " does not exist in the recorded commit")
        if local.is_dir():
            actual = {p.relative_to(local).as_posix(): blob_id(p)
                      for p in local.rglob("*") if p.is_symlink() or p.is_file()}
        else:
            actual = {"": blob_id(local)} if local.is_file() else {}
        for name in sorted(expected.keys() | actual.keys()):
            if expected.get(name) != actual.get(name):
                kind = ("missing" if name not in actual else
                        "added" if name not in expected else "edited")
                found.append(kind + " " + (item["local"] + "/" + name).rstrip("/"))
    return found


def check(source, root):
    with tempfile.TemporaryDirectory() as folder:
        # Commits and file lists only. No outside file is checked out or run.
        git(folder, "clone", "--quiet", "--bare", "--filter=blob:none", "--",
            source["repository"], "source.git")
        repo = Path(folder) / "source.git"
        commit = source["commit"]
        try:
            git(repo, "merge-base", "--is-ancestor", commit, "HEAD")
        except NotChecked:
            raise NotChecked("the recorded commit is not part of the current history")
        # A mistyped or moved path would otherwise look like "no news" forever.
        for path in source["watch"]:
            if not git(repo, "ls-tree", commit, "--", path).strip():
                raise NotChecked("watched path " + path + " does not exist in the recorded commit")
        changes = commit + "..HEAD"
        return {
            "head": git(repo, "rev-parse", "HEAD").strip(),
            "commits": git(repo, "log", "--format=%h %cs %s", changes, "--",
                           *source["watch"]).splitlines(),
            "files": git(repo, "diff", "--name-status", "--no-renames", commit, "HEAD", "--",
                         *source["watch"]).splitlines(),
            "stored": stored_differences(repo, source, root),
        }


def show(title, rows, everything):
    print("  " + title)
    limit = len(rows) if everything else SHOWN
    for row in rows[:limit]:
        print("    " + row.replace("\t", " "))
    if len(rows) > limit:
        print("    ... %d more, use --all" % (len(rows) - limit))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ids", nargs="*", help="check only these sources")
    parser.add_argument("--all", action="store_true", help="show every commit and file")
    parser.add_argument("--register", type=Path, default=ROOT / "sources.json")
    args = parser.parse_args()
    sources = json.loads(args.register.read_text(encoding="utf-8"))["sources"]
    unknown = set(args.ids) - {s["id"] for s in sources}
    if unknown:
        parser.error("not in the register: " + ", ".join(sorted(unknown)))
    failed = differs = False
    for source in sources:
        if args.ids and source["id"] not in args.ids:
            continue
        if source.get("status") == "linked":  # only a link to it: nothing to compare
            continue
        missing = [field for field in FIELDS if field not in source]
        if missing:
            failed = True
            print("%s\n  NOT CHECKED: missing in the register: %s" % (source["id"], ", ".join(missing)))
            continue
        print("%s (%s, last look %s)" % (source["id"], source["commit"][:10],
                                         source["reviewed"] or "never"))
        try:
            result = check(source, args.register.resolve().parent)
        except NotChecked as error:
            failed = True
            print("  NOT CHECKED: %s" % error)
            continue
        if result["commits"] or result["files"]:
            print("  now at " + result["head"])
            show("%d new commits in watched paths" % len(result["commits"]),
                 result["commits"], args.all)
            show("%d changed files" % len(result["files"]), result["files"], args.all)
        else:
            print("  no news in watched paths")
        if result["stored"]:
            differs = True
            show("STORED COPY DIFFERS from the recorded commit", result["stored"], True)
    return 2 if failed else 1 if differs else 0


if __name__ == "__main__":
    sys.exit(main())
