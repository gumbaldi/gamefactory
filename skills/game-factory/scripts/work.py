"""Track sequential evidence in the current game's private work directory."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import tempfile

from check_launch import CONTROLS, check_launch, validate_plan


ROUTES = {
    "plan": "scope proposal",
    "change": "scope implement test handover",
    "asset": "scope quality brief brief-review produce test result-review handover",
    "content": "scope quality brief brief-review produce integrate test result-review handover",
    "review": "scope access criteria observations verdict report",
    "partial": "scope limitation criteria observations verdict report",
    "line": "scope authorization script script-review render listen handover",
    "cast": "scope authorization trials audition qualify handover",
    "assignment": "scope prepare launch verify",
}

# A new version starts at each source step. A check must identify that same input.
VERSION_STARTS = {"brief", "produce", "integrate", "script", "render"}
EXCLUDED_ACTORS = {
    "brief-review": ("brief",),
    "result-review": ("brief", "brief-review", "produce", "integrate"),
    "script-review": ("script",),
    "listen": ("script", "script-review", "render"),
}


def validate(record):
    steps = ROUTES[record["route"]].split()
    if record["steps"] != steps:
        raise ValueError("Route changed. Reassess the work in a new record.")
    small = record.get("small", False)
    if not isinstance(small, bool) or (small and record["route"] not in ("asset", "content", "line")):
        raise ValueError("Use --small only for asset, content or line work")
    required = record["required"]
    done = record["done"]
    if not isinstance(required, dict) or not isinstance(done, list) or len(done) > len(steps):
        raise ValueError("Invalid record")
    for step, items in required.items():
        if step not in steps or not isinstance(items, list):
            raise ValueError("Invalid requirements")
        for item in items:
            check_text(item)
    actors = {}
    plan = None
    version = None
    for step, entry in zip(steps, done):
        actor = entry["actor"]
        check_text(actor)
        evidence = entry["evidence"]
        if entry["step"] != step or not isinstance(evidence, list) or len(evidence) != 1 + len(required.get(step, [])):
            raise ValueError(f"Expected {step} and evidence for each requirement")
        for item in evidence:
            check_text(item)
        if step == "prepare":
            plan = entry["settings"]
            validate_plan(plan)
        if step == "launch":
            failures = check_launch(plan, entry["settings"])
            if failures:
                raise ValueError(", ".join(failures))
        actors[step] = actor.strip().casefold()
        if not small and any(actors[step] == actors.get(other) for other in EXCLUDED_ACTORS.get(step, ())):
            raise ValueError(f"Reviewer is not independent for {step}")
        if step in VERSION_STARTS or (step == "implement" and "version" in entry):
            version = entry.get("version")
            check_text(version)
        elif step in EXCLUDED_ACTORS or (step == "test" and version is not None):
            if entry.get("version") != version:
                raise ValueError(f"{step} needs the same --version as the input")
    return steps[len(done):]


def check_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected non-empty text")


def update(record, args):
    pending = validate(record)
    if args.action == "status":
        return
    step = args.step
    if args.action == "reopen":
        index = record["steps"].index(step)
        if index >= len(record["done"]):
            raise ValueError("Only completed steps can be reopened")
        del record["done"][index:]
    elif args.action == "require":
        if step not in pending:
            raise ValueError("Choose a pending step")
        record["required"].setdefault(step, []).append(args.requirement)
    else:
        if not pending or pending[0] != step:
            raise ValueError(f"Pending steps: {pending}")
        entry = dict(step=step, actor=args.actor, evidence=args.evidence)
        if args.version is not None:
            check_text(args.version)
            entry["version"] = args.version
        if step in ("prepare", "launch"):
            settings = json.load(sys.stdin)
            if not isinstance(settings, dict):
                raise ValueError("Expected a settings object")
            fields = (*CONTROLS, "unavailable")
            entry["settings"] = {key: settings[key] for key in fields if key in settings}
        record["done"].append(entry)
    validate(record)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("pending", help="List open records without changing them")
    for action in ("start", "status", "require", "pass", "reopen"):
        command = commands.add_parser(action)
        command.add_argument("task")
        if action == "start":
            command.add_argument("route", choices=ROUTES)
            command.add_argument("--small", action="store_true",
                                 help="Allow the Director to check small jobs where no independent review is due")
        elif action != "status":
            command.add_argument("step")
        if action == "require":
            command.add_argument("requirement")
        if action == "pass":
            command.add_argument("--version", help="Revision of the artifact produced or checked")
            command.add_argument("actor")
            command.add_argument("evidence", nargs="+")
    args = parser.parse_args()
    folder = Path(".gamefactory/work")
    if folder.parent.is_symlink() or folder.is_symlink():
        parser.error("Use a local folder without symbolic links")
    if args.action == "pending":
        invalid = False
        for path in sorted(folder.glob("*.json")):
            try:
                if path.is_symlink():
                    raise ValueError("Symbolic link")
                record = json.loads(path.read_text(encoding="utf-8"))
                pending = validate(record)
                if pending:
                    print(path.stem, record["route"], pending[0])
            except (OSError, KeyError, ValueError, TypeError) as error:
                print(f"{path.name}: {error}", file=sys.stderr)
                invalid = True
        if invalid:
            sys.exit("Some records need reassessment.")
        return
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", args.task):
        parser.error("Use letters, digits, underscores or hyphens for the task ID")
    path = folder / (args.task + ".json")
    if path.is_symlink():
        parser.error("Use a local record without symbolic links")
    if args.action == "start":
        record = dict(route=args.route, steps=ROUTES[args.route].split(), required={}, done=[])
        if args.small:
            record["small"] = True
        validate(record)
        folder.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as file:
            json.dump(record, file)
    else:
        record = json.loads(path.read_text(encoding="utf-8"))
        update(record, args)
        if args.action != "status":
            file = tempfile.NamedTemporaryFile(dir=folder, mode="w", encoding="utf-8", delete=False)
            try:
                with file:
                    json.dump(record, file, indent=2)
                os.replace(file.name, path)
            finally:
                Path(file.name).unlink(missing_ok=True)
    pending = validate(record)
    if args.action == "status":
        print(json.dumps(record, indent=2))
    print("Pending:", " ".join(pending) or "none")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError) as error:
        sys.exit(f"Work record error: {error}")
