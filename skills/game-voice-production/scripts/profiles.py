"""Build and use immutable voice recipes for a specific Qwen3-TTS Base checkpoint."""
import argparse
import base64
import hashlib
from importlib.metadata import version
import io
import json
import os
from pathlib import Path
import platform
import random

from library import HOME, connect, store, required, encode
from qwen_cast import checkpoint, configure_inference

DEFAULTS = dict(do_sample=True, top_k=50, top_p=1.0, temperature=0.9,
                repetition_penalty=1.05, subtalker_dosample=True, subtalker_top_k=50,
                subtalker_top_p=1.0, subtalker_temperature=0.9, max_new_tokens=160,
                non_streaming_mode=False)


def take(db, key):
    row = db.execute("SELECT * FROM takes WHERE id=?", (key,)).fetchone()
    if not row or hashlib.sha256(row["audio"]).hexdigest() != row["digest"]:
        raise ValueError(f"Missing or damaged input {key}")
    return row


def build_recipe(db, spec, model, revision, runtime):
    for k in ("name", "origin", "reference", "transcript", "usage", "language"):
        required(spec, k)
    if type(spec.get("seed")) is not int or not 0 <= spec["seed"] < 2**32:
        raise ValueError("A uint32 seed is required")
    if set(spec) - {"name", "origin", "reference", "transcript", "identity", "language",
                    "usage", "seed", "direction", "settings"}:
        raise ValueError("Unexpected recipe field")
    extra = spec.get("settings", {})
    if not isinstance(extra, dict) or set(extra) - set(DEFAULTS):
        raise ValueError("Invalid generation settings")
    for field, value in extra.items():
        default = DEFAULTS[field]
        if type(value) is not type(default) or (type(default) is not bool and value <= 0):
            raise ValueError(f"Invalid value for {field}")
        if field.endswith("top_p") and value > 1:
            raise ValueError("top_p cannot exceed one")
    hashes = {k:take(db,required(spec,k))["digest"] for k in ("reference","identity") if k in spec}
    recipe = dict(spec, model=model, revision=revision, runtime=runtime, hashes=hashes,
                  settings={**DEFAULTS, **extra}, method="qwen-base-icl-v1")
    return recipe


def render(db, engine, recipe, text, torch, np, sf):
    def source(field):
        row = take(db, recipe[field])
        if row["digest"] != recipe["hashes"][field]:
            raise ValueError("Wrong audio reference")
        return sf.read(io.BytesIO(row["audio"]), dtype="float32")
    seed = recipe["seed"]
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    prompt = engine.create_voice_clone_prompt(ref_audio=source("reference"), ref_text=recipe["transcript"])
    if "identity" in recipe:
        speaker = engine.create_voice_clone_prompt(ref_audio=source("identity"), x_vector_only_mode=True)
        prompt[0].ref_spk_embedding = speaker[0].ref_spk_embedding
    waves, rate = engine.generate_voice_clone(text=text, language=recipe["language"],
                                              voice_clone_prompt=prompt, **recipe["settings"])
    samples = np.asarray(waves[0])
    if (samples.ndim != 1 or not np.isfinite(samples).all() or len(samples) < rate * .35
            or np.sqrt(np.mean(samples ** 2)) < .0001):
        raise ValueError("Empty, too short, silent or invalid output")
    peak = float(np.max(np.abs(samples)))
    gain = min(.92 / peak, .10 / float(np.sqrt(np.mean(samples ** 2))))
    output = io.BytesIO()
    sf.write(output, samples * gain, rate, format="WAV", subtype="PCM_16")
    return output.getvalue(), gain


def runtime_info(threads):
    return dict(python=platform.python_version(), torch=version("torch"), threads=threads,
                qwen_tts=version("qwen-tts"), transformers=version("transformers"),
                numpy=version("numpy"), soundfile=version("soundfile"),
                device="cpu", dtype="bfloat16", attention="sdpa")


def key_for(recipe):
    return hashlib.sha256(encode(recipe).encode()).hexdigest()[:24]


def load_recipe(db, key, model, revision, runtime):
    row = db.execute("SELECT recipe FROM profiles WHERE id=?", (key,)).fetchone()
    if not row:
        matches = db.execute("""SELECT p.id,p.recipe FROM profiles p JOIN takes t ON p.demo=t.id
                              WHERE t.profile=? AND t.model=? AND t.revision=?""",
                             (key, model, revision)).fetchall()
        if len(matches) != 1:
            raise ValueError("Unknown or ambiguous profile name. Choose a profile ID from the catalog.")
        row = matches[0]
        key = row["id"]
    recipe = json.loads(row["recipe"])
    if (key_for(recipe) != key or recipe["model"] != model or recipe["revision"] != revision
            or recipe["runtime"] != runtime or recipe["method"] != "qwen-base-icl-v1"):
        raise ValueError("Recipe, model or runtime mismatch. Requalify as a separate profile.")
    return recipe


def unpack(bundle, model, revision, runtime):
    recipe = bundle["recipe"]
    if (key_for(recipe) != bundle["id"] or recipe["model"] != model or recipe["revision"] != revision or recipe["runtime"] != runtime
            or recipe["method"] != "qwen-base-icl-v1"):
        raise ValueError("Incompatible bundle. Use the original checkpoint and runtime.")
    # Validate a portable recipe in an isolated database. Do not trust paths in an input file.
    db = connect(Path(":memory:"))
    for field in ("reference", "identity"):
        if field not in recipe:
            continue
        data = base64.b64decode(bundle["inputs"][field], validate=True)
        digest = hashlib.sha256(data).hexdigest()
        if digest != recipe["hashes"][field]:
            raise ValueError("Bundle input mismatch")
        db.execute("INSERT OR IGNORE INTO models VALUES (?,?)", (model, revision))
        db.execute("INSERT OR IGNORE INTO takes VALUES (?,?,?,?,?,?,?,?,?)",
                   (recipe[field],model,revision,"portable","input","{}",digest,data,""))
    spec = {k:v for k,v in recipe.items() if k not in ("model","revision","runtime","hashes","method")}
    if build_recipe(db, spec, model, revision, runtime) != recipe:
        raise ValueError("Unexpected bundle content")
    return db, recipe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--db", type=Path, default=HOME/"voices.sqlite3")
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--qualify", type=Path, help="Local JSON array of proposed profiles")
    choice.add_argument("--bundle", type=Path, help="Standalone JSON recipe exported from the listening page")
    choice.add_argument("--profile", help="Speak using a validated profile ID or unique name")
    parser.add_argument("--text", required=True)
    parser.add_argument("--output", type=Path, help="New WAV path for a single render")
    parser.add_argument("--threads", type=int, default=3)
    parser.add_argument("--authorized-reference", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.text.strip() or args.threads < 1:
        parser.error("Provide a line and a positive thread count")
    if not args.qualify and not args.output and not args.check:
        parser.error("Provide --output for the new line")
    if args.output and (args.qualify or args.output.exists()):
        parser.error("Use a new output file with --profile or --bundle")
    os.umask(0o077)
    db = None if args.bundle else connect(args.db)
    mode, model, revision = checkpoint(args.folder)
    if mode != "base":
        parser.error("A Qwen3-TTS Base checkpoint is required")
    runtime = runtime_info(args.threads)
    if args.bundle:
        db, recipe = unpack(json.loads(args.bundle.read_text(encoding="utf-8")), model, revision, runtime)
        recipes = [recipe]
    elif args.profile:
        recipes = [load_recipe(db, args.profile, model, revision, runtime)]
    else:
        recipes = [build_recipe(db, spec, model, revision, runtime)
                   for spec in json.loads(args.qualify.read_text(encoding="utf-8"))]
    if not recipes:
        parser.error("No profile supplied")
    for recipe in recipes:
        if args.qualify and args.text.strip().casefold() == recipe["transcript"].casefold():
            parser.error("Use a new line to demonstrate the voice")
        for field in recipe["hashes"]:
            if take(db, recipe[field])["digest"] != recipe["hashes"][field]:
                parser.error("Input mismatch")
    print(model, revision, len(recipes), "profiles", flush=True)
    if args.check:
        return
    if not args.authorized_reference:
        parser.error("Confirm the use of these references with --authorized-reference")
    configure_inference()
    import numpy as np
    import torch
    import soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(args.threads)
    engine = Qwen3TTSModel.from_pretrained(str(args.folder.resolve()), device_map="cpu",
                                           dtype=torch.bfloat16, attn_implementation="sdpa")
    for recipe in recipes:
        key = key_for(recipe)
        if args.qualify and db.execute("SELECT 1 FROM profiles WHERE id=?", (key,)).fetchone():
            print("Already qualified",key,flush=True)
            continue
        audio, gain = render(db, engine, recipe, args.text.strip(), torch, np, sf)
        meta = dict(model=model, revision=revision, origin=recipe["origin"], profile=recipe["name"],
                    recipe_id=key, text=args.text.strip(), usage=recipe["usage"], synthetic=True,
                    gain=gain, language=recipe["language"], parent=recipe["reference"],
                    status="Tested" if args.qualify else "Render")
        if args.qualify:
            with db:
                sample = store(db, meta, audio)
                db.execute("INSERT INTO profiles VALUES (?,?,?,?)", (key,encode(recipe),sample,model))
            print(key, recipe["name"], sample, flush=True)
        else:
            with args.output.open("xb") as target:
                target.write(audio)
            print(key, recipe["name"], args.output, "gain", gain, flush=True)


if __name__ == "__main__":
    main()
