"""Private, model-scoped voice auditions. Standard library only, Python 3.10+."""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import sqlite3
import wave

HOME = Path(os.environ.get("GAMEFACTORY_VOICES", Path.home()/".local/share/gamefactory/voices"))
SCHEMA = """
CREATE TABLE IF NOT EXISTS models (
    id TEXT NOT NULL, revision TEXT NOT NULL, PRIMARY KEY (id, revision)
);
CREATE TABLE IF NOT EXISTS takes (
    id TEXT PRIMARY KEY, model TEXT NOT NULL, revision TEXT NOT NULL,
    origin TEXT NOT NULL, profile TEXT NOT NULL, metadata TEXT NOT NULL,
    digest TEXT NOT NULL, audio BLOB NOT NULL, created TEXT NOT NULL,
    FOREIGN KEY(model,revision) REFERENCES models(id,revision)
);
CREATE TABLE IF NOT EXISTS profiles (
    id TEXT PRIMARY KEY, recipe TEXT NOT NULL,
    demo TEXT NOT NULL REFERENCES takes(id), model TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reviews (
    take_id TEXT PRIMARY KEY REFERENCES takes(id),
    favorite INTEGER NOT NULL, notes TEXT NOT NULL
);
"""


def connect(path):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(SCHEMA)
    return db


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)


def required(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"Expected nonempty, trimmed string for {key}")
    return value


def store(db, record, audio):
    meta = dict(record)
    model, rev, origin, profile = (required(meta, k) for k in ("model", "revision", "origin", "profile"))
    for k in ("language", "text", "usage", "status"):
        required(meta, k)
    if "parent" in meta and not db.execute("SELECT 1 FROM takes WHERE id=?", (meta["parent"],)).fetchone():
        raise ValueError("Reference take does not exist")
    with wave.open(io.BytesIO(audio), "rb") as wav:
        frames, rate = wav.getnframes(), wav.getframerate()
        if (wav.getnchannels(), wav.getsampwidth()) != (1, 2) or not frames or not rate:
            raise ValueError("Expected nonempty mono PCM16 WAV")
        pcm = wav.readframes(frames)
        if len(pcm) != frames * 2 or not any(pcm):
            raise ValueError("Truncated or silent WAV")
    digest = hashlib.sha256(audio).hexdigest()
    meta.update(rate=rate, duration=round(frames / rate, 3))
    raw = encode(meta)
    key = hashlib.sha256((digest + raw).encode()).hexdigest()[:24]
    db.execute("INSERT OR IGNORE INTO models VALUES (?,?)", (model, rev))
    db.execute("INSERT INTO takes VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING",
               (key, model, rev, origin, profile, raw, digest, audio, datetime.now(timezone.utc).isoformat()))
    return key


def import_manifest(db, path):
    items = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(items, list) or not items:
        raise ValueError("Expected an array of take records")
    ids = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Invalid take record")
        audio = (path.parent / required(item, "file")).resolve()
        if not audio.is_relative_to(path.parent.resolve()):
            raise ValueError("Keep WAVs in the manifest directory or a subdirectory")
        del item["file"]
        ids.append(store(db, item, audio.read_bytes()))
    return ids


def review(db, path):
    items = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(items, list):
        raise ValueError("Expected an exported review list")
    for item in items:
        if (not isinstance(item, dict) or type(item.get("favorite")) is not bool
                or not isinstance(item.get("notes"), str)):
            raise ValueError("Invalid review")
        db.execute("INSERT OR REPLACE INTO reviews VALUES (?,?,?)",
                   (required(item, "id"), item["favorite"], item["notes"]))


def take(db, key):
    row = db.execute("SELECT * FROM takes WHERE id=?", (key,)).fetchone()
    if not row or hashlib.sha256(row["audio"]).hexdigest() != row["digest"]:
        raise ValueError(f"Missing or damaged attachment {key}")
    return row


def attachment(db, key):
    return base64.b64encode(take(db, key)["audio"]).decode("ascii")


def catalog(db, output, model=None, revision=None):
    if revision and not model:
        raise ValueError("Choose --model with --revision")
    items = []
    for row in db.execute("""SELECT t.id,metadata,digest,favorite,notes,p.recipe FROM profiles p
            JOIN takes t ON p.demo=t.id LEFT JOIN reviews r ON r.take_id=t.id
            WHERE (? IS NULL OR t.model=?) AND (? IS NULL OR revision=?)
            ORDER BY origin,profile""", (model, model, revision, revision)):
        recipe = json.loads(row["recipe"])
        meta = {**json.loads(row["metadata"]), **recipe}
        inputs = {field:attachment(db, recipe[field]) for field in recipe["hashes"]}
        items.append(dict(id=row["id"], meta=meta, sha256=row["digest"],
                          favorite=bool(row["favorite"]), notes=row["notes"] or "",
                          bundle=encode(dict(id=meta["recipe_id"], recipe=recipe, inputs=inputs)), wav=attachment(db, row["id"])))
    if not items:
        raise ValueError("No matching qualified profiles")
    template = Path(__file__).with_name("audition.html").read_text(encoding="utf-8")
    page = template.replace("__TAKES__", encode(items).replace("<", "\\u003c"))
    if output.suffix.lower() != ".html":
        raise ValueError("Use an .html path for the private listening page")
    output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=HOME/"voices.sqlite3")
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("import", "review"):
        commands.add_parser(action).add_argument("file", type=Path)
    commands.add_parser("list")
    commands.add_parser("inputs")
    page = commands.add_parser("page")
    page.add_argument("--output", type=Path, default=HOME/"audition.html")
    page.add_argument("--model")
    page.add_argument("--revision")
    export = commands.add_parser("export")
    export.add_argument("id")
    export.add_argument("directory", type=Path)
    args = parser.parse_args()
    with connect(args.db) as db:
        if args.action == "import":
            print(*import_manifest(db, args.file), sep="\n")
        elif args.action == "review":
            review(db, args.file)
        elif args.action == "page":
            if args.output.resolve() == args.db.resolve():
                raise ValueError("Output must differ from the database")
            catalog(db, args.output, args.model, args.revision)
            print(args.output)
        elif args.action == "inputs":
            for row in db.execute("SELECT id,model,revision,origin,profile FROM takes ORDER BY origin,profile"):
                print(*row, sep="\t")
        elif args.action == "list":
            for row in db.execute("""SELECT p.id,t.model,revision,origin,profile,coalesce(favorite,0)
                    FROM profiles p JOIN takes t ON p.demo=t.id LEFT JOIN reviews ON take_id=t.id ORDER BY t.model,revision,origin,profile"""):
                print(*row, sep="\t")
        else:
            if not db.execute("SELECT 1 FROM takes WHERE id=?", (args.id,)).fetchone():
                parser.error("Unknown take ID")
            row = take(db, args.id)
            args.directory.mkdir(mode=0o700, parents=True, exist_ok=False)
            (args.directory/"take.wav").write_bytes(row["audio"])
            meta = dict(json.loads(row["metadata"]), file="take.wav")
            (args.directory/"manifest.json").write_text(encode([meta]), encoding="utf-8")


if __name__ == "__main__":
    main()
