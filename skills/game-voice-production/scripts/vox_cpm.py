"""CPU adapter for local VoxCPM2 checkpoints and original or authorized references."""
from contextlib import ExitStack
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
from unittest.mock import patch

from library import temporary_directory

MODEL = "openbmb/VoxCPM2"
METHOD = "voxcpm2-reference-v1"
DEFAULTS = dict(cfg_value=2.0, inference_timesteps=10, max_len=400,
                retry_badcase_max_times=1, continuation=False)


def checkpoint(folder):
    config = json.loads((folder / "config.json").read_text(encoding="utf-8"))
    if config.get("architecture") != "voxcpm2":
        raise ValueError("A VoxCPM2 checkpoint is required")
    files = sorted(f for f in folder.iterdir()
                   if f.suffix in {".json", ".txt", ".model", ".safetensors", ".pth", ".py"})
    names = {f.name for f in files}
    if not ({"model.safetensors", "tokenizer.json"} <= names and
            names.intersection({"audiovae.safetensors", "audiovae.pth"})):
        raise ValueError("Missing VoxCPM2 weights, audio decoder or tokenizer")
    digest = hashlib.sha256()
    for f in files:
        digest.update(f.name.encode() + b"\0" + str(f.stat().st_size).encode() + b"\0")
        with f.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
    return MODEL, "sha256:" + digest.hexdigest()


def runtime_info(threads):
    return dict(python=platform.python_version(), torch=version("torch"), threads=threads,
                voxcpm=version("voxcpm"), transformers=version("transformers"),
                numpy=version("numpy"), soundfile=version("soundfile"),
                device="cpu", dtype="bfloat16")


def load(folder, torch):
    """Use the checkpoint tensors directly to avoid a second full set of weights."""
    def on_meta(init):
        def construct(layer, *args, **kwargs):
            kwargs["device"] = "meta"
            init(layer, *args, **kwargs)
        return construct

    def assign(model, state, strict=True):
        return torch.nn.Module.load_state_dict(model, state, strict=True, assign=True)

    # Scope the compatibility changes to loading in this single-process runner.
    with ExitStack() as stack:
        if getattr(torch.jit, "script", None) is None:
            stack.enter_context(patch.object(torch.jit, "script", lambda f: f, create=True))
        from voxcpm import VoxCPM
        from voxcpm.model.voxcpm2 import VoxCPM2Model
        for layer in (torch.nn.Linear, torch.nn.Embedding):
            stack.enter_context(patch.object(layer, "__init__", on_meta(layer.__init__)))
        stack.enter_context(patch.object(VoxCPM2Model, "load_state_dict", assign))
        return VoxCPM(str(folder.resolve()), enable_denoiser=False, optimize=False, device="cpu")


def generate(engine, recipe, text, audio):
    settings = dict(recipe["settings"])
    style = settings.pop("style", None)
    if style:
        text = f"({style}){text}"
    with temporary_directory("voice-reference", private=True) as directory:
        path = Path(directory) / "reference.wav"
        path.write_bytes(audio)
        if settings.pop("continuation"):
            settings.update(prompt_wav_path=str(path), prompt_text=recipe["transcript"])
        samples = engine.generate(text=text, reference_wav_path=str(path), **settings)
        return samples, engine.tts_model.sample_rate
