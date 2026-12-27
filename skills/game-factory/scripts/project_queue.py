"""Shared work queue for games without a tracker. See QUEUE.md.

Run in the game root. Only explicit updates write files. No Git operations
change the index, commits or branches.
"""
import argparse
from collections import Counter
from graphlib import TopologicalSorter
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


KINDS = ("task", "test", "assignment", "decision", "delivery", "finding")
STATES = ("RETEST", "VERIFY", "ACTIVE", "OPEN", "BLOCKED")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def label(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", value),
            "Use a short identifier with letters, digits, hyphens or underscores")
    return value


def detail(value):
    require(isinstance(value, str) and value.isprintable() and
            value.strip().casefold() not in ("", "-", "tbd", "unknown", "ok", "pass", "passed", "done"),
            "Provide a specific, single-line observation or instruction")
    return value.strip()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate field or ID: {key}")
        result[key] = value
    return result


def read(path):
    require(not path.is_symlink(), f"Unexpected link: {path}")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def write(path, data):
    out = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    try:
        with out:
            json.dump(data, out, ensure_ascii=False, indent=2)
            out.write("\n")
        os.replace(out.name, path)
    finally:
        Path(out.name).unlink(missing_ok=True)


def check_scopes(scopes):
    require(isinstance(scopes, list) and scopes and len(set(scopes)) == len(scopes),
            "Supply distinct scopes")
    for scope in scopes:
        require(label(scope).lower() != "all", "Reserved scope: all")


def validate(item, scopes):
    require(item["kind"] in KINDS, "Unknown work kind")
    needs = item["needs"]
    require(isinstance(needs, list) and len(needs) == len(set(needs)), "Invalid dependencies")
    for child in needs:
        label(child)
    check_scopes(item["scopes"])
    require(set(item["scopes"]) <= set(scopes), "Unknown scope in work item")
    for key in ("owner", "source", "issue", "check"):
        detail(item[key])
    require(type(item["cycle"]) is int and item["cycle"] > 0, "Invalid cycle")
    require(item["state"] in STATES, "Invalid active state")
    if item["state"] == "BLOCKED":
        require(item["previous"] in STATES[:-1], "Invalid blocked state")
        detail(item["reason"])
        detail(item["resume"])
    if item["state"] in ("RETEST", "VERIFY") or item.get("previous") in ("RETEST", "VERIFY"):
        detail(item["build"])
    require(isinstance(item.get("returns", []), list), "Invalid return history")


def check_links(items):
    graph = TopologicalSorter()
    for uid, item in items.items():
        graph.add(uid, *item["needs"])
        for child in item["needs"]:
            if child in items:
                require(set(item["scopes"]) <= set(items[child]["scopes"]),
                        f"Include the parent scopes on {child} first")
    graph.prepare()


def validate_queue(queue):
    check_scopes(queue["scopes"])
    require(isinstance(queue["items"], dict), "Expected work items by ID")
    for uid, item in queue["items"].items():
        label(uid)
        validate(item, queue["scopes"])
    check_links(queue["items"])
    return queue


def archive(root, uid, cycle):
    folder = root / "archive" / label(uid)
    require(not folder.parent.is_symlink() and not folder.is_symlink(), "Invalid archive folder")
    return folder / f"{cycle}.json"


def check_closure(record, uid, scopes):
    require(record["id"] == uid and record["state"] == "DONE", f"Invalid closure: {uid}")
    validate(dict(record, state="RETEST"), scopes)
    for field in ("reviewer", "original", "neighbor", "evidence"):
        detail(record[field])
    require(record["original_result"] == record["neighbor_result"] == "PASS",
            "Both checks must pass. Use return for a failed retest.")
    require(isinstance(record["verified_cycles"], dict) and
            set(record["verified_cycles"]) == set(record["needs"]) and
            all(type(n) is int and n > 0 for n in record["verified_cycles"].values()),
            f"{uid}: missing dependency evidence")
    require(record["original"] != record["neighbor"], f"Missing distinct neighbor result: {uid}")


def match(before, after, uid):
    for key in ("source", "issue", "check", "kind"):
        require(before[key] == after[key], f"{uid}: changed {key}")
    require(set(before["needs"]) <= set(after["needs"]), f"{uid}: lost dependency")
    require(set(before["scopes"]) <= set(after["scopes"]), f"{uid}: lost scope")


def audit(root, current, base):
    """Audit the transition from a shared checkpoint, including later reopens."""
    require(not base.startswith("-"), "Invalid base revision")
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", base + "^{commit}"],
        encoding="utf-8").strip()
    ref = f"{commit}:{root.as_posix()}/active.json"
    old = subprocess.check_output(["git", "show", ref], encoding="utf-8")
    previous = validate_queue(json.loads(old, object_pairs_hook=unique))
    require(set(previous["scopes"]) <= set(current["scopes"]), "Missing registered scope")
    history = root / "archive"
    require(not history.is_symlink(), "Invalid archive folder")
    # A rollback can remove both a reopened cycle and its receipt. Old proofs
    # are immutable. New files are checked against the plan and active IDs.
    diff = subprocess.run(["git", "--literal-pathspecs", "diff", "--quiet", "--no-ext-diff",
                           "--no-textconv", "--no-renames", "--diff-filter=DMT", commit,
                           "--", history.as_posix()])
    require(diff.returncode == 0, f"Check {history}: prior records changed or unreadable since {base}")
    for uid, before in previous["items"].items():
        after = current["items"].get(uid)
        if after:
            require(after["cycle"] >= before["cycle"], f"{uid}: cycle moved backwards")
            match(before, after, uid)
        if not after or after["cycle"] > before["cycle"]:
            closed = read(archive(root, uid, before["cycle"]))
            check_closure(closed, uid, current["scopes"])
            require(closed["cycle"] == before["cycle"], f"{uid}: wrong closure cycle")
            match(before, closed, uid)

    # Reopening leaves a separate receipt so a merge dropping the active row is detectable.
    for marker in history.glob("*/*.reopen"):
        uid = marker.parent.name
        path = archive(root, uid, int(marker.stem))
        row = current["items"].get(uid)
        if not path.is_file() and (not row or row["cycle"] != int(marker.stem)):
            raise ValueError(f"{uid}: lost reopened finding")
    return previous


def verified(root, uid, scopes):
    """Retrieve only the explicitly required proof for a completed obligation."""
    folder = archive(root, uid, 1).parent
    cycle = max((int(path.stem) for path in folder.glob("*.json")), default=0)
    require(cycle > 0, f"{uid}: missing queue entry or acceptance evidence")
    path = archive(root, uid, cycle)
    require(not path.with_name(f"{cycle + 1}.reopen").exists(), f"{uid}: missing reopened work")
    proof = read(path)
    check_closure(proof, uid, scopes)
    require(proof["cycle"] == cycle, f"{uid}: wrong closure cycle")
    return proof


def dependencies(root, queue, expected):
    """Fetch only the named items and their dependency graph, including archived links."""
    pending = list(expected)
    seen = {}
    while pending:
        uid = pending.pop()
        if uid in seen:
            continue
        item = queue["items"].get(uid)
        if item is None:
            item = verified(root, uid, queue["scopes"])
        seen[uid] = item
        pending.extend(item["needs"])
    check_links(seen)
    return seen


def check_expected(root, queue, scopes, expected, *, closing=None):
    """A gate reports active work as pending. Closing needs every descendant done."""
    promises = [entry.partition(":") for entry in expected]
    seen = dependencies(root, queue, [label(uid) for uid, _, _ in promises])
    for uid, separator, child in promises:
        if separator:
            require(label(child) in seen[uid]["needs"], f"{uid}: missing required dependency {child}")
    for uid, item in seen.items():
        require(scopes == ["all"] or set(scopes).intersection(item["scopes"]),
                f"{uid}: outside requested scope")
        if item["state"] != "DONE" and uid != closing:
            continue
        for child in item["needs"]:
            proof = seen[child]
            if proof["state"] != "DONE":
                require(closing is None, f"{uid}: unfinished dependency {child}")
                continue
            if uid != closing:
                require(proof["cycle"] == item["verified_cycles"][child],
                        f"{uid}: review changed dependency {child}")
            require(proof["kind"] != "test" or proof["build"] == item["build"],
                    f"{child}: required test covers a different revision than {uid}")
    return seen


def report(queue, scopes, offset, owner=None, state=None, previous=None):
    if scopes == ["all"]:
        scopes = queue["scopes"]
    check_scopes(scopes)
    require(set(scopes) <= set(queue["scopes"]), "Unknown scope. Check the package plan.")
    selected = set(scopes)
    rows = [(uid, item) for uid, item in queue["items"].items()
            if selected.intersection(item["scopes"])
            and (owner is None or item["owner"] == owner)
            and (state is None or item["state"] == state)]
    if previous is not None:
        # Compare endpoints only after audit has checked missing IDs and scope changes.
        before = {uid for uid, item in previous["items"].items()
                  if item["kind"] == "finding" and selected.intersection(item["scopes"])}
        now = {uid for uid, item in rows if item["kind"] == "finding"}
        print(f"Pending findings {len(before)} -> {len(now)} "
              f"({len(now - before)} entered, {len(before - now)} closed)")
    counts = Counter(item["state"] for _, item in rows)
    print(f"{len(rows)} unresolved. " + " ".join(
        f"{state} {counts[state]}" for state in STATES))
    rows.sort(key=lambda pair: STATES.index(pair[1]["state"]))
    for uid, item in rows[offset:offset + 3]:
        print(uid, item["state"], item["kind"], ",".join(item["scopes"])[:36], item["owner"][:30],
              item["issue"][:88])
    if len(rows) > offset + 3:
        print(f"More at offset {offset + 3}")
    return bool(rows)


def save_once(path, record, conflict="Reconcile interrupted write using the original input."):
    if path.exists():
        require(read(path) == record, conflict)
    else:
        write(path, record)


def change(root, queue, args):
    items = queue["items"]
    action = args.action
    if action == "register":
        queue["scopes"].extend(args.scopes)
        return
    uid = label(args.id)
    if action == "add":
        require(uid not in items and not archive(root, uid, 1).parent.exists(), "ID already used")
        items[uid] = dict(state="OPEN", kind=args.kind, needs=[], cycle=1, scopes=args.scopes, owner=args.owner,
                          source=args.source, issue=args.issue, check=args.check)
        return
    if action == "reopen":
        record = read(archive(root, uid, args.cycle))
        check_closure(record, uid, queue["scopes"])
        require(record["cycle"] == args.cycle and not archive(root, uid, args.cycle + 1).exists(),
                "Use the latest closure")
        if uid in items:
            # A crash can leave both the old active row and its receipt. A changed
            # dependency needs a fresh review cycle, never an edited receipt.
            active = items[uid]
            require(active["state"] in ("VERIFY", "RETEST") and
                    all(record.get(key) == value for key, value in active.items() if key != "state"),
                    f"{uid}: active work differs from the interrupted closure")
        item = {key: record[key] for key in ("kind", "needs", "scopes", "owner", "source", "issue", "check")}
        items[uid] = dict(item, state="OPEN", cycle=args.cycle + 1, recurrence=detail(args.reason))
        save_once(archive(root, uid, args.cycle + 1).with_suffix(".reopen"),
                  {"reason": args.reason})
        return
    item = items[uid]
    state = item["state"]
    path = archive(root, uid, item["cycle"])
    recovery = (f"Retry the identical close for {uid}. If inputs changed, "
                f"use reopen {uid} {item['cycle']} REASON and verify again.")
    require(action == "close" or not path.exists(), recovery)
    if action == "include":
        item["scopes"].extend(args.scopes)
        dependencies(root, queue, [uid])
    elif action == "require":
        require(args.child in items, "Register the child task first")
        item["needs"].append(args.child)
        dependencies(root, queue, [uid])
    elif action == "start":
        require(state == "OPEN", "Only open items can be claimed")
        item.update(state="ACTIVE", owner=detail(args.owner))
    elif action == "block":
        require(state != "BLOCKED", "Already blocked")
        item.update(state="BLOCKED", reason=detail(args.reason), resume=detail(args.resume),
                    previous=state)
    elif action == "resume":
        require(state == "BLOCKED", "Only blocked items can resume")
        item["state"] = item.pop("previous")
        item.pop("resume")
        item.pop("reason")
    elif action in ("retest", "submit"):
        require(state == "ACTIVE", "Take ownership first")
        item.update(state="RETEST" if item["kind"] == "finding" else "VERIFY",
                    build=detail(args.build))
    elif action == "return":
        require(state in ("ACTIVE", "RETEST", "VERIFY"), "Expected active work or a retest")
        item.setdefault("returns", []).append(detail(args.reason))
        item.update(state="OPEN")
        item.pop("build", None)
    elif action == "close":
        require(state in ("RETEST", "VERIFY") and args.build == item["build"],
                "Verify the assigned revision first")
        require(not path.with_name(f"{item['cycle'] + 1}.reopen").exists(),
                f"{uid}: retry the interrupted reopen with its original reason")
        checked = check_expected(root, queue, item["scopes"], [uid], closing=uid)
        verified_cycles = {child: checked[child]["cycle"] for child in item["needs"]}
        record = dict(item, id=uid, state="DONE", verified_cycles=verified_cycles,
                      reviewer=detail(args.reviewer), original=detail(args.original),
                      original_result=args.original_result, neighbor_result=args.neighbor_result,
                      neighbor=detail(args.neighbor), evidence=detail(args.evidence))
        check_closure(record, uid, queue["scopes"])
        path.parent.mkdir(parents=True, exist_ok=True)
        # Write proof first. An interruption leaves the item active and can be retried.
        save_once(path, record, recovery)
        del items[uid]



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", default="docs/work-queue", type=Path)
    commands = parser.add_subparsers(dest="action", required=True)
    for action, fields in {
        "init": "", "register": "", "status": "", "gate": "", "show": "id",
        "add": "id owner source issue check", "include": "id", "start": "id owner",
        "require": "id child", "submit": "id build",
        "block": "id reason resume", "resume": "id", "retest": "id build", "return": "id reason",
        "close": "id build reviewer original_result original neighbor_result neighbor evidence", "reopen": "id cycle reason"
    }.items():
        command = commands.add_parser(action)
        for field in fields.split():
            command.add_argument(field, type=int if field == "cycle" else str)
        if action in ("init", "register", "add", "include", "gate"):
            command.add_argument("scopes", nargs="+")
        if action == "add":
            command.add_argument("--kind", choices=KINDS, default="finding")
        if action == "status":
            command.add_argument("scopes", nargs="*", default=["all"])
            command.add_argument("--offset", type=int, default=0)
            command.add_argument("--owner")
            command.add_argument("--state", choices=STATES)
        if action == "show":
            command.add_argument("--cycle", type=int)
        if action == "gate":
            command.add_argument("--expect", nargs="+", action="extend",
                                 help="IDs or PARENT:CHILD links from the plan or review")
            command.add_argument("--base", help="Also reconcile active IDs at a previous Git revision")
    args = parser.parse_args()
    root = args.dir
    require(not root.is_absolute() and ".." not in root.parts and root.parts and
            ".git" not in root.parts and root.resolve() == Path.cwd() / root,
            "Choose a project-relative directory without links")
    active = root / "active.json"
    if args.action in ("status", "gate", "show"):
        require(args.action != "gate" or not (root / ".writing").exists(),
                "Cannot check acceptance during a queue update")
        queue = validate_queue(read(active))
        if args.action == "show":
            uid = label(args.id)
            if args.cycle is None:
                record = queue["items"][uid]
            else:
                record = read(archive(root, uid, args.cycle))
                check_closure(record, uid, queue["scopes"])
                require(record["cycle"] == args.cycle, "Wrong closure cycle")
            print(json.dumps(record, ensure_ascii=False, separators=(",", ":")))
            return 0
        previous = None
        if args.action == "gate" and args.base:
            previous = audit(root, queue, args.base)
        offset = getattr(args, "offset", 0)
        require(offset >= 0, "Invalid offset")
        if args.action == "gate" and args.expect:
            check_expected(root, queue, args.scopes, args.expect)
        if args.action == "gate" and not args.expect:
            print("Plan unchecked. Use --expect for promised IDs and dependencies.")
        pending = report(queue, args.scopes, offset, getattr(args, "owner", None),
                         getattr(args, "state", None), previous=previous)
        return int(args.action == "gate" and pending)

    if args.action == "init":
        root.mkdir(parents=True, exist_ok=True)
    lock = root / ".writing"
    lock.mkdir()
    try:
        if args.action == "init":
            require(not active.exists() and not active.is_symlink() and not (root / "archive").exists(),
                    "Queue already exists")
            queue = dict(scopes=args.scopes, items={})
        else:
            queue = validate_queue(read(active))
            change(root, queue, args)
        write(active, validate_queue(queue))
        if args.action == "close":
            print(f"Archived {args.id}")
    finally:
        lock.rmdir()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        print(f"Work queue error: {error}", file=sys.stderr)
        sys.exit(2)
