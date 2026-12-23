"""Render one sound effect from a text description with MOSS-SoundEffect v2.0, on the CPU.

Run it with the Python and the environment that `setup.py where moss-sound` prints:

    python "$MOSS_RUNNER" "a heavy wooden door slams shut in a stone hall" door.wav --seconds 3

The model always computes 30 seconds and cuts the wanted part out, so a short sound costs as much
time as a long one. Fewer --steps are faster and usually rougher.
"""

import argparse
import os
import sys
import types
from pathlib import Path


def stand_in_for_audiotools():
    """The model code takes two names from `descript-audiotools`, which would pull in a large tree
    of packages that inference never uses. Its model loader also runs code stored in a weights file;
    this one reads tensors and plain values only."""
    import torch

    class BaseModel(torch.nn.Module):
        @classmethod
        def load(cls, path):
            stored = torch.load(path, map_location="cpu", weights_only=True)
            model = cls(**stored["metadata"]["kwargs"])
            model.load_state_dict(stored["state_dict"], strict=False)
            return model.eval()

    package = types.ModuleType("audiotools")
    package.AudioSignal = object
    package.ml = types.ModuleType("audiotools.ml")
    package.ml.BaseModel = BaseModel
    sys.modules.update({"audiotools": package, "audiotools.ml": package.ml})


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("prompt", help="what is heard, in English or Chinese")
    parser.add_argument("output", type=Path, help="the WAV file to write")
    parser.add_argument("--seconds", type=float, default=5.0, help="1 to 30 (default 5)")
    parser.add_argument("--steps", type=int, default=50, help="solver steps (default 50, the model card says 100)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--threads", type=int, default=min(12, os.cpu_count() or 1))
    args = parser.parse_args()
    if not args.output.resolve().parent.is_dir():  # found out now, not after computing
        parser.error("no such folder: %s" % args.output.parent)

    sys.stdout.reconfigure(line_buffering=True)  # show progress when the output goes to a file
    os.environ["HF_HUB_OFFLINE"] = "1"  # everything it needs was installed by the setup
    os.environ["TORCHDYNAMO_DISABLE"] = "1"  # compiling the model is for graphics cards
    sys.path.insert(0, os.environ["MOSS_CODE"])
    import soundfile
    import torch

    torch.set_num_threads(args.threads)
    stand_in_for_audiotools()
    torch.set_default_dtype(torch.bfloat16)  # keeps the memory of loading near that of running
    from moss_soundeffect_v2 import MossSoundEffectPipeline

    pipe = MossSoundEffectPipeline.from_pretrained(os.environ["MOSS_MODEL"], device="cpu", torch_dtype=torch.bfloat16)
    audio = pipe(args.prompt, seconds=args.seconds, num_inference_steps=args.steps, seed=args.seed)
    soundfile.write(args.output, audio[0].float().clamp(-1, 1).T.numpy(), pipe.sample_rate, subtype="PCM_16")
    print("wrote %s" % args.output)


if __name__ == "__main__":
    main()
