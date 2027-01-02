"""Private, model-scoped voice auditions. Standard library only, Python 3.10+."""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import io
import json
import os
import re
from pathlib import Path
import sqlite3
import sys
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "game-factory/scripts"))
try:
    from scratch import temporary_directory
finally:
    sys.path.pop(0)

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
CREATE TABLE IF NOT EXISTS heard (
    voice TEXT PRIMARY KEY REFERENCES profiles(id), traits TEXT NOT NULL
);
"""
SEXES = ("male", "female", "unclear")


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


def hear(db, path):
    """Record what a voice sounds like, beside the direction it was ordered with."""
    items = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(items, list) or not items:
        raise ValueError("Expected an array of listening results")
    for item in items:
        traits = {k: v for k, v in item.items() if k != "id"}
        for k in ("listener", "character"):
            required(traits, k)
        if set(traits) - {"listener", "character", "sex", "age", "pitch", "native", "notes"}:
            raise ValueError("Unexpected listening field")
        if traits.get("sex") not in SEXES or type(traits.get("age")) is not int:
            raise ValueError("Give sex as " + ", ".join(SEXES) + " and the apparent age as a number")
        if type(traits.get("pitch", 1)) is not int or traits.get("pitch", 1) < 1:
            raise ValueError("Give the median pitch in whole Hz")
        native = traits.get("native", {})
        if not isinstance(native, dict) or any(type(v) is not int or not 0 <= v <= 10 for v in native.values()):
            raise ValueError("Give native as languages with 0 to 10")
        if not db.execute("SELECT 1 FROM profiles WHERE id=?", (required(item, "id"),)).fetchone():
            raise ValueError("Unknown profile ID " + item["id"])
        db.execute("INSERT OR REPLACE INTO heard VALUES (?,?)", (item["id"], encode(traits)))


def in_short(raw):
    """One readable line of a listening result."""
    if not raw:
        return "not heard yet"
    traits = json.loads(raw)
    native = ", ".join(f"{k} {v}/10" for k, v in traits.get("native", {}).items())
    pitch = f", {traits['pitch']} Hz" if "pitch" in traits else ""
    return f"{traits['sex']}, about {traits['age']}{pitch}, {traits['character']}" + (f" ({native})" if native else "")


def source_models(db, recipe):
    """Keep the original input models separate from the renderer, even for split voices."""
    sources = {}
    for field in ("reference", "identity"):
        if field in recipe:
            row = db.execute("SELECT model,revision FROM takes WHERE id=?", (recipe[field],)).fetchone()
            if not row:
                raise ValueError(f"Missing {field} take")
            sources[field] = dict(row)
    return sources


def is_archived(sources):
    """Every direct input can color the sound, including a separate performance cue."""
    return "reference" not in sources or any(
        not re.fullmatch(r"Qwen/Qwen3-TTS-12Hz-\d+(?:\.\d+)?B-VoiceDesign", source["model"])
        for source in sources.values())


def find(db, words="", sex=None, age=None, language=None, native=8, limit=5,
         model=None, source_model=None, *, archive=False):
    """Return the few voices that fit best, with what speaks for and against them."""
    wanted = {w for w in re.findall(r"\w+", words.casefold()) if len(w) > 2}
    found = []
    for row in db.execute("""SELECT p.id,p.recipe,t.profile,t.metadata,h.traits FROM profiles p
            JOIN takes t ON p.demo=t.id JOIN heard h ON h.voice=p.id"""):
        traits = json.loads(row["traits"])
        if sex and traits["sex"] != sex:
            continue
        if language and traits.get("native", {}).get(language, 0) < native:
            continue
        away = max(age[0] - traits["age"], traits["age"] - age[1], 0) if age else 0
        if away > 5:
            continue
        recipe = json.loads(row["recipe"])
        if model and model.casefold() not in recipe["model"].casefold():
            continue
        sources = source_models(db, recipe)
        if is_archived(sources) != archive:
            continue
        if source_model and not any(source_model.casefold() in s["model"].casefold() for s in sources.values()):
            continue
        text = " ".join((row["profile"], traits["character"], traits.get("notes", ""))).casefold()
        hits = sum(w in text for w in wanted)
        found.append((-hits, away, row["profile"], dict(traits, id=row["id"], name=row["profile"],
                     model=recipe["model"], revision=recipe["revision"], source_models=sources,
                     usage=json.loads(row["metadata"])["usage"])))
    return [item for *_, item in sorted(found, key=lambda entry: entry[:3])[:limit]]


def span(text):
    """Read an age such as 40 or 50-80."""
    low, _, high = text.partition("-")
    return int(low), int(high or low)


def take(db, key):
    row = db.execute("SELECT * FROM takes WHERE id=?", (key,)).fetchone()
    if not row or hashlib.sha256(row["audio"]).hexdigest() != row["digest"]:
        raise ValueError(f"Missing or damaged attachment {key}")
    return row


def attachment(db, key):
    return base64.b64encode(take(db, key)["audio"]).decode("ascii")


def catalog(db, output, model=None, revision=None, *, archive=False):
    if revision and not model:
        raise ValueError("Choose --model with --revision")
    items = []
    for row in db.execute("""SELECT t.id,metadata,digest,favorite,notes,p.recipe,h.traits FROM profiles p
            JOIN takes t ON p.demo=t.id LEFT JOIN reviews r ON r.take_id=t.id LEFT JOIN heard h ON h.voice=p.id
            WHERE (? IS NULL OR t.model=?) AND (? IS NULL OR revision=?)
            ORDER BY origin,profile""", (model, model, revision, revision)):
        recipe = json.loads(row["recipe"])
        sources = source_models(db, recipe)
        if is_archived(sources) != archive:
            continue
        meta = {**json.loads(row["metadata"]), **recipe, "source_models": sources}
        inputs = {field:attachment(db, recipe[field]) for field in recipe["hashes"]}
        items.append(dict(id=row["id"], meta=meta, sha256=row["digest"],
                          heard=in_short(row["traits"]) + (" · by " + json.loads(row["traits"])["listener"] if row["traits"] else ""),
                          favorite=bool(row["favorite"]), notes=row["notes"] or "",
                          bundle=encode(dict(id=meta["recipe_id"], recipe=recipe, inputs=inputs,
                                             source_models=sources)), wav=attachment(db, row["id"])))
    if not items:
        raise ValueError("No matching qualified profiles")
    template = Path(__file__).with_name("audition.html").read_text(encoding="utf-8")
    page = template.replace("__ARCHIVE__", encode(archive)).replace("__TAKES__", encode(items).replace("<", "\\u003c"))
    if output.suffix.lower() != ".html":
        raise ValueError("Use an .html path for the private listening page")
    output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=HOME/"voices.sqlite3")
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("import", "review", "heard"):
        commands.add_parser(action).add_argument("file", type=Path)
    listing = commands.add_parser("list")
    search = commands.add_parser("find", help="Show the few voices that fit a character")
    search.add_argument("words", nargs="*", help="words for the sound, such as low rough calm")
    search.add_argument("--sex", choices=SEXES)
    search.add_argument("--age", type=span, help="apparent age, such as 40 or 50-80")
    search.add_argument("--language", help="language the voice has to speak, such as German")
    search.add_argument("--native", type=int, default=8, help="how native it has to sound, 0 to 10")
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--model", help="Part of the model name for new dialogue")
    search.add_argument("--source-model", help="Part of the reference or identity model name")
    commands.add_parser("inputs")
    page = commands.add_parser("page")
    page.add_argument("--output", type=Path)
    page.add_argument("--model")
    page.add_argument("--revision")
    for command in (listing, search, page):
        command.add_argument("--archive", action="store_true",
                             help="Show only historical profiles outside the Qwen VoiceDesign cast")
    export = commands.add_parser("export")
    export.add_argument("id")
    export.add_argument("directory", type=Path)
    args = parser.parse_args()
    with connect(args.db) as db:
        if args.action == "import":
            print(*import_manifest(db, args.file), sep="\n")
        elif args.action == "review":
            review(db, args.file)
        elif args.action == "heard":
            hear(db, args.file)
        elif args.action == "page":
            if args.output is None:
                args.output = HOME / ("archive.html" if args.archive else "audition.html")
            if args.output.resolve() == args.db.resolve():
                raise ValueError("Output must differ from the database")
            catalog(db, args.output, args.model, args.revision, archive=args.archive)
            print(args.output)
        elif args.action == "inputs":
            for row in db.execute("SELECT id,model,revision,origin,profile FROM takes ORDER BY origin,profile"):
                print(*row, sep="\t")
        elif args.action == "find":
            found = find(db, " ".join(args.words), args.sex, args.age, args.language, args.native, args.limit,
                         args.model, args.source_model, archive=args.archive)
            for item in found:
                print(encode(item))
            if not found:
                print("No archived voice fits." if args.archive else
                      "No voice fits. Loosen --age or --native, or design one with Qwen VoiceDesign.")
        elif args.action == "list":
            for row in db.execute("""SELECT p.id,t.model,revision,origin,t.profile,coalesce(favorite,0),traits,p.recipe
                    FROM profiles p JOIN takes t ON p.demo=t.id LEFT JOIN reviews ON take_id=t.id
                    LEFT JOIN heard h ON h.voice=p.id ORDER BY t.model,revision,origin,t.profile"""):
                sources = source_models(db, json.loads(row["recipe"]))
                if is_archived(sources) == args.archive:
                    print(*row[:-2], in_short(row["traits"]), encode(sources), sep="\t")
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
