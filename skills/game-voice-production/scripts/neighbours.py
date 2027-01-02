"""Shortlist synthetic demos for blind listening. All comparisons stay local."""
import argparse
from contextlib import closing
import io
import json
import os
from pathlib import Path
import sqlite3
from types import SimpleNamespace

from library import HOME, is_archived, source_models, take
from profiles import key_for
from qwen_cast import configure_inference


def encoder(folder):
    """Use only the speaker encoder in the local Qwen Base safetensors file."""
    config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
    if config.get("tts_model_type") != "base" or config["speaker_encoder_config"]["sample_rate"] != 24000:
        raise ValueError("Expected Qwen3-TTS Base with its 24 kHz speaker encoder")
    configure_inference()
    import numpy as np
    import soundfile as sf
    import torch
    from scipy.signal import resample_poly
    from safetensors import safe_open
    from qwen_tts.core.models.configuration_qwen3_tts import Qwen3TTSSpeakerEncoderConfig
    from qwen_tts.core.models.modeling_qwen3_tts import Qwen3TTSSpeakerEncoder, Qwen3TTSForConditionalGeneration

    torch.set_num_threads(3)
    model = Qwen3TTSSpeakerEncoder(Qwen3TTSSpeakerEncoderConfig(**config["speaker_encoder_config"]))
    with safe_open(str(folder / "model.safetensors"), framework="pt", device="cpu") as weights:
        model.load_state_dict({k.removeprefix("speaker_encoder."): weights.get_tensor(k)
                               for k in weights.keys() if k.startswith("speaker_encoder.")})
    engine = SimpleNamespace(speaker_encoder=model.eval().bfloat16(), device="cpu", dtype=torch.bfloat16)

    @torch.no_grad()
    def vector(data):
        sound, rate = sf.read(io.BytesIO(data), dtype="float32")
        if sound.ndim != 1 or rate not in (24000, 48000):
            raise ValueError("Expected mono 24 or 48 kHz demos")
        if rate == 48000:
            sound = resample_poly(sound, 1, 2)
        embedding = Qwen3TTSForConditionalGeneration.extract_speaker_embedding(engine, sound, 24000)
        values = embedding.float().flatten().numpy()
        length = np.linalg.norm(values)
        if not np.isfinite(length) or not length:
            raise ValueError("Invalid speaker embedding")
        return values / length

    return vector


def vectors(path, embed):
    result = {}
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        for row in db.execute("SELECT id,recipe,demo FROM profiles"):
            recipe = json.loads(row["recipe"])
            if is_archived(source_models(db, recipe)):
                continue
            demo = take(db, row["demo"])
            meta = json.loads(demo["metadata"])
            if meta.get("synthetic") is not True:
                continue
            if key_for(recipe) != row["id"] or meta.get("recipe_id") != row["id"]:
                raise ValueError("Profile or demo mismatch")
            result[row["id"]] = embed(demo["audio"])
    return result


def nearest(key, vector, pool, limit):
    ranking = [(float(vector @ value), other) for other, value in pool.items() if other != key]
    return [{"id": other, "cosine": round(score, 5)} for score, other in sorted(ranking, reverse=True)[:limit]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="+", help="Qualified synthetic profile IDs in the trial or main library")
    parser.add_argument("--db", type=Path, default=HOME / "voices.sqlite3")
    parser.add_argument("--trial-db", type=Path, help="Compare trials to each other and to the main library")
    parser.add_argument("--base", type=Path, default=Path(os.environ.get("GAMEFACTORY_TTS_BASE", HOME / "runtime/base")))
    parser.add_argument("--limit", type=int, default=2, help="Nearest other demos per library")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("Use a positive shortlist size")
    os.umask(0o077)
    embed = encoder(args.base)
    library = vectors(args.db, embed)
    trials = vectors(args.trial_db, embed) if args.trial_db else library
    if set(args.ids) - trials.keys():
        parser.error("Choose active profile IDs with synthetic demos from the selected database")
    for key in args.ids:
        result = dict(id=key, library=nearest(key, trials[key], library, args.limit))
        if args.trial_db:
            result["trial"] = nearest(key, trials[key], trials, args.limit)
        print(json.dumps(result))


if __name__ == "__main__":
    main()
