"""Generate a small audition batch with trusted local Qwen3-TTS checkpoints."""
import argparse
import atexit
import hashlib
from importlib.metadata import version
import io
import json
import os
from pathlib import Path
import platform
import random
from time import perf_counter

import voice_run
from library import HOME, connect, store, required, take, temporary_directory


def configure_inference():
    os.environ["HF_HUB_OFFLINE"] = "1"
    if "NUMBA_CACHE_DIR" not in os.environ:
        # Audio resampling may otherwise try to write beside read-only packages.
        cache = temporary_directory("voice-cache", private=True)
        atexit.register(cache.cleanup)
        os.environ["NUMBA_CACHE_DIR"] = cache.name


def checkpoint(folder):
    config = json.loads((folder / "config.json").read_text())
    mode = config["tts_model_type"]
    suffix = {"base": "Base", "voice_design": "VoiceDesign"}[mode]
    size = {"1b7": "1.7B", "0b6": "0.6B"}[config["tts_model_size"]]
    if config["tokenizer_type"] != "qwen3_tts_tokenizer_12hz":
        raise ValueError("This runner expects a 12 Hz Qwen3-TTS tokenizer")
    digest = hashlib.sha256()
    for part in (folder, folder / "speech_tokenizer"):
        files = sorted(f for f in part.iterdir() if f.suffix in {".json", ".txt", ".safetensors", ".model"})
        if not any(f.suffix == ".safetensors" for f in files):
            raise ValueError("Missing checkpoint weights in " + part.name)
        for f in files:
            digest.update(f.relative_to(folder).as_posix().encode() + b"\0")
            digest.update(str(f.stat().st_size).encode() + b"\0")
            with f.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
    return mode, f"Qwen/Qwen3-TTS-12Hz-{size}-{suffix}", "sha256:" + digest.hexdigest()


def validate(job, mode, db):
    fields = {"origin", "profile", "text", "language", "usage", "seed", "settings"}
    fields |= {"direction"} if mode == "voice_design" else {"parent", "reference_text"}
    if not isinstance(job, dict) or set(job) - fields:
        raise ValueError("Unknown job fields or incompatible mode")
    for field in fields - {"seed", "settings"}:
        required(job, field)
    if type(job.get("seed")) is not int or not 0 <= job["seed"] < 2**32:
        raise ValueError("Expected uint32 seed")
    settings = job.get("settings", {})
    allowed = {"top_k", "top_p", "temperature", "repetition_penalty", "subtalker_top_k",
               "subtalker_top_p", "subtalker_temperature", "max_new_tokens"}
    if not isinstance(settings, dict) or set(settings) - allowed:
        raise ValueError("Unsupported generation setting")
    for key, value in settings.items():
        if type(value) not in (int, float) or not 0 < value < float("inf"):
            raise ValueError(f"Invalid {key}")
        if key.endswith("top_p") and value > 1:
            raise ValueError("Expected top_p <= 1")
        if (key.endswith("top_k") or key == "max_new_tokens") and type(value) is not int:
            raise ValueError(f"Integer required for {key}")
    if mode == "base":
        take(db, job["parent"])


def run():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("jobs", type=Path)
    cli.add_argument("--db", type=Path, default=HOME/"voices.sqlite3")
    cli.add_argument("--threads", type=int, default=4)
    cli.add_argument("--dtype", choices=("float32", "bfloat16"), default="bfloat16")
    cli.add_argument("--check", action="store_true", help="Validate and fingerprint without loading the model")
    cli.add_argument("--authorized-reference", action="store_true", help="Confirm permission for the chosen Base inputs")
    args = voice_run.parse_args(cli)
    os.umask(0o077)
    mode, model, revision = checkpoint(args.folder)
    jobs = json.loads(args.jobs.read_text(encoding="utf-8"))
    if not isinstance(jobs, list) or not jobs or args.threads < 1:
        cli.error("Supply an array of jobs and a positive thread count")
    db = connect(args.db)
    for job in jobs:
        validate(job, mode, db)
    print(model, revision, len(jobs), "jobs", flush=True)
    if args.check:
        return
    if mode == "base" and not args.authorized_reference:
        cli.error("Verify rights and transcript before using --authorized-reference")
    configure_inference()
    import numpy as np
    import torch
    import soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(args.threads)
    runtime = dict(python=platform.python_version(), system=platform.platform(),
                   torch=torch.__version__, transformers=version("transformers"),
                   qwen_tts=version("qwen-tts"), numpy=np.__version__, soundfile=sf.__version__,
                   threads=args.threads, device="cpu", dtype=args.dtype, attention="sdpa")
    start = perf_counter()
    engine = Qwen3TTSModel.from_pretrained(str(args.folder.resolve()), device_map="cpu",
             dtype=getattr(torch, args.dtype), attn_implementation="sdpa")
    if args.timing:
        voice_run.report(start)
    for job in jobs:
        start = perf_counter()
        seed = job["seed"]
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        opts = engine._merge_generate_kwargs(**{"max_new_tokens": 150, **job.get("settings", {})})
        opts["non_streaming_mode"] = mode == "voice_design"
        inputs = dict(text=job["text"], language=job["language"], **opts)
        if mode == "voice_design":
            waves, rate = engine.generate_voice_design(instruct=job["direction"], **inputs)
        else:
            row = take(db, job["parent"])
            ref = sf.read(io.BytesIO(row["audio"]), dtype="float32")
            waves, rate = engine.generate_voice_clone(ref_audio=ref, ref_text=job["reference_text"], **inputs)
        samples = np.asarray(waves[0])
        if (not np.isfinite(samples).all() or len(samples) < rate * 0.25
                or np.sqrt(np.mean(samples ** 2)) < .0001):
            raise ValueError("Invalid generated audio")
        peak = float(np.max(np.abs(samples)))
        gain = min(1.0, 0.98 / peak)
        output = io.BytesIO()
        sf.write(output, samples * gain, rate, format="WAV", subtype="PCM_16")
        if args.timing:
            voice_run.report(start, output.getvalue())
        meta = dict(job, model=model, revision=revision, runtime=runtime, settings=opts,
                    original_peak=peak, gain=gain, status="Audition", synthetic=True)
        with db:
            print(store(db, meta, output.getvalue()), job["profile"], flush=True)


if __name__ == "__main__":
    run()
