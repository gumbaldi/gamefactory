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

from library import HOME, connect, store, required, encode, take
from qwen_cast import checkpoint, configure_inference

DEFAULTS = dict(do_sample=True, top_k=50, top_p=1.0, temperature=0.9,
                repetition_penalty=1.05, subtalker_dosample=True, subtalker_top_k=50,
                subtalker_top_p=1.0, subtalker_temperature=0.9, max_new_tokens=160,
                non_streaming_mode=False)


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
    parser.add_argument("--text", required=True, action="append",
                        help="The line. Repeat to try other spellings or punctuation of it")
    parser.add_argument("--output", type=Path, help="New WAV path. Several takes are numbered: line-1.wav, line-2.wav")
    parser.add_argument("--takes", type=int, default=1, help="Takes of each text, with the seed counted up")
    parser.add_argument("--language", help="Speak a line in another language than the profile's")
    parser.add_argument("--temperature", type=float, help="Try another talker temperature for these takes")
    parser.add_argument("--threads", type=int, default=3)
    parser.add_argument("--authorized-reference", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    texts = [text.strip() for text in args.text]
    if not all(texts) or args.threads < 1 or args.takes < 1 or (args.temperature is not None and args.temperature <= 0):
        parser.error("Provide a line and a positive thread count, takes and temperature")
    if args.qualify and (len(texts) > 1 or args.takes > 1 or args.language or args.temperature):
        parser.error("A profile is qualified with one line and its own settings")
    if not args.qualify and not args.output and not args.check:
        parser.error("Provide --output for the new line")
    outputs = [args.output]
    if args.output and len(texts) * args.takes > 1:
        outputs = [args.output.with_stem(f"{args.output.stem}-{i}") for i in range(1, len(texts) * args.takes + 1)]
    if args.output and (args.qualify or any(path.exists() for path in outputs)):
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
        if args.qualify and texts[0].casefold() == recipe["transcript"].casefold():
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
        if not args.qualify:
            # Trying things out never touches the profile. The recipe below is a copy.
            trial = dict(recipe, language=args.language or recipe["language"], settings=dict(recipe["settings"]))
            if args.temperature:
                trial["settings"]["temperature"] = args.temperature
            jobs = [(text, number) for text in texts for number in range(args.takes)]
            for path, (text, number) in zip(outputs, jobs):
                trial["seed"] = (recipe["seed"] + number) % 2**32
                try:
                    audio, gain = render(db, engine, trial, text, torch, np, sf)
                except ValueError as problem:
                    if len(jobs) == 1:
                        raise
                    print(key, path, "failed:", problem, flush=True)
                    continue
                with path.open("xb") as target:
                    target.write(audio)
                print(key, recipe["name"], path, "gain", gain, "seed", trial["seed"], json.dumps(text, ensure_ascii=False), flush=True)
            continue
        audio, gain = render(db, engine, recipe, texts[0], torch, np, sf)
        meta = dict(model=model, revision=revision, origin=recipe["origin"], profile=recipe["name"],
                    recipe_id=key, text=texts[0], usage=recipe["usage"], synthetic=True,
                    gain=gain, language=recipe["language"], parent=recipe["reference"], status="Tested")
        with db:
            sample = store(db, meta, audio)
            db.execute("INSERT INTO profiles VALUES (?,?,?,?)", (key,encode(recipe),sample,model))
        print(key, recipe["name"], sample, flush=True)


if __name__ == "__main__":
    main()
