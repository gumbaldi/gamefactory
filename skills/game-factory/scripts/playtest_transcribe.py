#!/usr/bin/env python3
"""Write down what was said in a playtest, with the time of every word. Runs offline.

  playtest_transcribe.py SESSION --language de

Needs the faster-whisper package. Another recognizer works too if it writes the same
transcript.json: {"words": [{"start": 1.2, "end": 1.5, "word": "this", "probability": 0.9}]}
"""
import argparse
import json
import sys
from pathlib import Path


RATE = 16000


def spans(events, length):
    """Return the stretches with an open microphone. Everything else is silence."""
    start = next((event for event in events if event["type"] == "start"), {})
    if start.get("voice") != "pointing":
        return [(0.0, length)]
    ends = {event["moment"]: event["t"] for event in events if event["type"] == "moment_end"}
    return [(max(0.0, event["t"] - 0.3), min(length, ends.get(event["id"], length) + 0.6))
            for event in events if event["type"] == "moment"]


def without_invented_end(words):
    """Drop a closing phrase the model adds in silence. Its words are improbable and take no time."""
    for index, word in enumerate(words):
        rest = words[index:]
        if (word["probability"] < 0.05 and word["end"] <= word["start"] and len(rest) >= 4
                and sum(w["end"] <= w["start"] for w in rest) * 2 > len(rest)):
            return words[:index]
    return words


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("session", type=Path)
    parser.add_argument("--language", help="spoken language, such as en or de. Detected if omitted")
    parser.add_argument("--model", default="medium", help="model name or folder")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--download", action="store_true", help="allow fetching a missing model")
    args = parser.parse_args()
    audio = args.session / "audio.webm"
    if not audio.is_file():
        raise SystemExit(f"No voice recording in {args.session}")
    try:
        from faster_whisper import WhisperModel
        from faster_whisper.audio import decode_audio
    except ImportError:
        raise SystemExit("The faster-whisper package is missing in this Python environment.")
    from playtest import read_events
    sound = decode_audio(str(audio), sampling_rate=RATE)
    length = len(sound) / RATE
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=args.threads,
                         local_files_only=not args.download)
    # Each moment on its own. In one run over a real session with long pauses and a list of
    # expected names, whole remarks were missing and the names appeared in their place.
    def hear(span):
        start, end = span
        found, info = model.transcribe(sound[int(start * RATE):int(end * RATE)], language=args.language,
                                       word_timestamps=True, vad_filter=True, condition_on_previous_text=False,
                                       hallucination_silence_threshold=1.0)
        part = [{"start": round(start + word.start, 2), "end": round(start + word.end, 2),
                 "word": word.word.strip(), "probability": round(word.probability, 2)}
                for segment in found for word in segment.words or []]
        part = without_invented_end(part)
        print(f"{start:.0f} s: {len(part)} words from {end - start:.0f} s", flush=True)
        return part, info.language

    heard = [hear(span) for span in spans(read_events(args.session), length)]
    words = [word for part, _ in heard for word in part]
    language = args.language or (heard[0][1] if heard else None)
    data = {"language": language, "duration": round(length, 2), "model": args.model, "words": words}
    (args.session / "transcript.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(words)} words from {length:.0f} s of recording")
    return 0


if __name__ == "__main__":
    sys.exit(main())
