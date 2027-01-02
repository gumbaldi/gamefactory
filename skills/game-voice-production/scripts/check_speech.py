#!/usr/bin/env python3
"""Compare recorded lines with their text. Runs on this computer, without a paid service.

  check_speech.py line.wav --text "The road is clear." --language en
  check_speech.py lines.json --language de      [{"file": "a.wav", "text": "..."}, ...]

Reports missing, added and different words, words the recognizer was unsure of, and a start
or end that may be cut off. Exit code 1 means there is something to listen to. It hears words
only: a wrong stress, an accent, a voice of the wrong age or a flat reading pass unnoticed.

Needs the faster-whisper package, in this Python or in the one named by GAMEFACTORY_SPEECH_PYTHON.
"""
import argparse
import difflib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import unicodedata

RATE = 16000
SPEECH = Path.home() / ".local/share/gamefactory/speech/bin/python"


def plain(word):
    """Reduce a word to what can be heard: no case, no punctuation, no marks around it."""
    return "".join(c for c in unicodedata.normalize("NFC", word).casefold() if c.isalnum())


def words_of(text):
    return [w for w in (plain(part) for part in re.split(r"[\s\-–—/]+", text)) if w]


def compare(text, heard, unsure=0.5):
    """Return remarks on one line. `heard` holds {"word", "probability"} in order."""
    want = words_of(text)
    got = [(part, item["probability"]) for item in heard for part in words_of(item["word"])]
    found = []
    match = difflib.SequenceMatcher(None, want, [word for word, _ in got], autojunk=False)
    for kind, a, b, c, d in match.get_opcodes():
        left, right = " ".join(want[a:b]), " ".join(word for word, _ in got[c:d])
        if kind == "equal":
            found += [f"unsure: {word} ({sure:.2f})" for word, sure in got[c:d] if sure < unsure]
        elif left.replace(" ", "") == right.replace(" ", ""):
            continue
        elif kind == "delete":
            found.append(f"missing: {left}")
        elif kind == "insert":
            found.append(f"added: {right}")
        else:
            found.append(f"expected: {left}, heard: {right}")
    return found


def edges(sound, rate=RATE):
    """Name a start or end that is loud right up to the edge of the file."""
    import numpy as np
    size = max(1, int(rate * 0.02))
    if len(sound) < 4 * size:
        return ["very short"]
    level = [float(np.sqrt(np.mean(np.square(sound[i:i + size])))) for i in range(0, len(sound) - size + 1, size)]
    loud = max(level) * 0.25
    return [name for name, value in (("start may be cut off", level[0]), ("end may be cut off", level[-1]))
            if loud > 0 and value > loud]


def jobs_of(args, parser):
    if args.input.suffix.lower() != ".json":
        if not args.text:
            parser.error("Give the --text the recording should say")
        return [(args.input, args.text, args.language)]
    data = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        parser.error("Expected a list of recordings")
    return [(args.input.parent / row["file"], row["text"], row.get("language", args.language)) for row in data]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path, help="a recording, or a JSON list of recordings")
    parser.add_argument("--text", help="what the recording should say")
    parser.add_argument("--language", required=True, help="language code of the line, such as en or de")
    parser.add_argument("--model", default="medium", help="model name or folder")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--download", action="store_true", help="allow fetching a missing model")
    args = parser.parse_args()
    jobs = jobs_of(args, parser)
    missing = [str(path) for path, _, _ in jobs if not path.is_file()]
    if missing:
        parser.error("No such recording: " + ", ".join(missing))
    if importlib.util.find_spec("faster_whisper") is None:
        other = Path(os.environ.get("GAMEFACTORY_SPEECH_PYTHON", SPEECH))
        if other.is_file() and not os.environ.get("GAMEFACTORY_SPEECH_STARTED"):
            os.environ["GAMEFACTORY_SPEECH_STARTED"] = "1"
            os.execv(other, [str(other), "-B", *sys.argv])
        raise SystemExit("The faster-whisper package is missing. Name a Python that has it in GAMEFACTORY_SPEECH_PYTHON.")
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=args.threads,
                         local_files_only=not args.download)
    # Write numbers out, or "twelve" comes back as "12" and looks like a fault.
    known = model.hf_tokenizer
    digits = [n for n in range(known.get_vocab_size()) if any(c.isdigit() for c in known.decode([n], skip_special_tokens=True))]
    marked = 0
    for path, text, language in jobs:
        sound = decode_audio(str(path), sampling_rate=RATE)
        # The expected text is not passed on as a hint. The model would repeat it instead of listening.
        parts, _ = model.transcribe(sound, language=language, word_timestamps=True, beam_size=5,
                                    condition_on_previous_text=False, suppress_tokens=[-1, *digits])
        heard = [{"word": word.word, "probability": word.probability} for part in parts for word in part.words or []]
        remarks = compare(text, heard) + edges(sound)
        marked += bool(remarks)
        print(json.dumps({"file": str(path), "heard": "".join(item["word"] for item in heard).strip(),
                          "seconds": round(len(sound) / RATE, 2), "remarks": remarks}, ensure_ascii=False), flush=True)
    return 1 if marked else 0


if __name__ == "__main__":
    sys.exit(main())
