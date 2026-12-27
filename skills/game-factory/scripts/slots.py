"""Share a local pool of interchangeable test slots. Never start or stop a process."""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
import sys


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pool", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("init").add_argument("slots", nargs="+")
    for action in ("status", "pause", "resume"):
        actions.add_parser(action)
    for action in ("request", "claim", "release", "cancel"):
        command = actions.add_parser(action)
        command.add_argument("owner")
        if action == "request":
            command.add_argument("task")
            command.add_argument("--watch", nargs="+", type=Path, default=[])
        else:
            command.add_argument("ticket")
        if action in ("claim", "request"):
            command.add_argument("build")
    args = parser.parse_args()
    for value in [*vars(args).values(), *getattr(args, "slots", [])]:
        if isinstance(value, str) and not value.strip():
            parser.error("Supply nonempty identifiers")
    return args


def digest(path):
    if not path.is_file():
        raise ValueError(f"Expected a regular file at {path}")
    result = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(65536), b""):
            result.update(block)
    return result.hexdigest()


def changes(job):
    changed = []
    for name, original in json.loads(job["inputs"]).items():
        try:
            if digest(Path(name)) == original:
                continue
        except (OSError, ValueError):
            pass
        changed.append(name)
    return changed


def offer(db):
    """Reserve each free slot for the oldest waiter in the same transaction."""
    free = db.execute("SELECT name FROM slots EXCEPT SELECT slot FROM jobs ORDER BY name").fetchall()
    waiting = db.execute("SELECT ticket, owner, task FROM jobs WHERE slot IS NULL "
                         "ORDER BY rowid LIMIT ?", (len(free),))
    offers = []
    for (name,), job in zip(free, waiting.fetchall()):
        db.execute("UPDATE jobs SET slot=? WHERE ticket=?", (name, job["ticket"]))
        offers.append(dict(job, slot=name))
    return offers


def update(db, args):
    action = args.action
    if action == "init":
        db.execute("CREATE TABLE gamefactory_slot_pool (paused INTEGER NOT NULL)")
        db.execute("INSERT INTO gamefactory_slot_pool VALUES (0)")
        db.execute("CREATE TABLE slots (name TEXT UNIQUE NOT NULL)")
        db.executemany("INSERT INTO slots VALUES (?)", [(slot,) for slot in args.slots])
        db.execute("CREATE TABLE jobs (ticket TEXT UNIQUE, owner TEXT UNIQUE, task TEXT UNIQUE, "
                   "build TEXT, inputs TEXT, slot TEXT UNIQUE, running INTEGER DEFAULT 0)")
    state = db.execute("SELECT paused FROM gamefactory_slot_pool").fetchall()
    if len(state) != 1 or state[0][0] not in (0, 1):
        raise ValueError("Invalid pool state")
    paused = state[0][0]
    if action == "status":
        jobs = []
        for job in db.execute("SELECT * FROM jobs ORDER BY rowid"):
            info = dict(job)
            info["watch"] = list(json.loads(info.pop("inputs")))
            jobs.append(dict(info, changed=changes(job)))
        return dict(paused=bool(paused), slots=[row[0] for row in db.execute("SELECT name FROM slots")],
                    jobs=jobs)
    if action in ("pause", "resume"):
        paused = action == "pause"
        db.execute("UPDATE gamefactory_slot_pool SET paused=?", (paused,))
    if paused and action in ("request", "claim"):
        raise ValueError("Pool paused")
    result = {"paused": bool(paused)}
    if action == "request":
        ticket = secrets.token_hex(8)
        inputs = {str(path.absolute()): digest(path) for path in args.watch}
        db.execute("INSERT INTO jobs (ticket, owner, task, build, inputs) VALUES (?, ?, ?, ?, ?)",
                   (ticket, args.owner, args.task, args.build, json.dumps(inputs)))
        result["ticket"] = ticket
    if action in ("claim", "cancel", "release"):
        job = db.execute("SELECT * FROM jobs WHERE ticket=? AND owner=?",
                         (args.ticket, args.owner)).fetchone()
        if job is None or bool(job["running"]) != (action == "release"):
            raise ValueError("Check owner, ticket and running state with status")
        if action == "claim":
            if job["slot"] is None:
                raise ValueError("Still waiting for a slot")
            if job["build"] != args.build or changes(job):
                raise ValueError("Inputs changed. Inspect status, cancel and request again")
            db.execute("UPDATE jobs SET running=1 WHERE ticket=?", (args.ticket,))
            result["slot"] = job["slot"]
        else:
            if action == "release":
                result["changed"] = changes(job)
            db.execute("DELETE FROM jobs WHERE ticket=?", (args.ticket,))
    result["offers"] = [] if paused else offer(db)
    return result


def run(args):
    path = args.pool
    if args.action == "init":
        if len(set(args.slots)) != len(args.slots):
            raise ValueError("Choose distinct slots")
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    if path.is_symlink() or not path.is_file():
        raise ValueError("Use the existing local pool file")
    read_only = args.action == "status"
    uri = path.resolve().as_uri() + ("?mode=ro" if read_only else "?mode=rw")
    with closing(sqlite3.connect(uri, uri=True)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN" if read_only else "BEGIN IMMEDIATE")
        return update(db, args)


if __name__ == "__main__":
    try:
        print(json.dumps(run(arguments())))
    except (OSError, sqlite3.Error, ValueError) as error:
        sys.exit(f"Slot operation failed: {error}")
