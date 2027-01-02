#!/usr/bin/env python3
"""Show pictures and play sounds to a model that can see and hear, and save its answer.

  ask_senses.py --ask question.txt --out answer.json a.wav b.wav
  ask_senses.py --ask question.txt --out answer.json --schema form.json OUT/scene.json

Sound needs a model that hears. This script reaches one through the local app server of the Codex
command line and the subscription signed in there. It picks the first listed model that takes sound.
The files go to that service. An agent that can open sound files itself does not need this script.
A .json input is a list of {"text"}, {"image"} and {"audio"} entries with paths beside it.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import threading
import wave

from scratch import temporary_directory

PICTURES = {".png", ".jpg", ".jpeg", ".webp"}
PAUSE = 0.5  # seconds of silence after a loose recording
SOUNDS = {".wav", ".mp3", ".m4a", ".ogg", ".webm"}


def with_pause(path, folder):
    """Copy a WAV file with silence after it. Where files stopped right after the last sound,
    a model reported cut-off words that were complete."""
    try:
        with wave.open(str(path), "rb") as source:
            shape, data = source.getparams(), source.readframes(source.getnframes())
    except (wave.Error, EOFError):
        return path
    copy = Path(folder) / f"{len(list(Path(folder).iterdir()))}.wav"
    with wave.open(str(copy), "wb") as target:
        target.setparams(shape)
        quiet = b"\x80" if shape.sampwidth == 1 else b"\0" * shape.sampwidth
        target.writeframes(data + quiet * shape.nchannels * int(PAUSE * shape.framerate))
    return copy


def beside(listing, name, endings):
    """Resolve an entry of a list. The files leave this computer, so a list may only name
    pictures and sounds in its own folder."""
    base = listing.parent.resolve()
    target = (base / name).resolve()
    if not target.is_relative_to(base) or target.suffix.lower() not in endings:
        raise ValueError(f"Not a picture or sound beside {listing}: {name}")
    return target


def items_of(paths, folder=None):
    """Turn files into the parts of a question. Loose files are numbered, their names stay hidden."""
    parts, count = [], 0
    def add(kind, path):
        if not path.is_file():
            raise ValueError(f"No such file: {path}")
        parts.append({"type": kind, "path": str(path.resolve())})
    for path in paths:
        if path.suffix.lower() == ".json":
            for entry in json.loads(path.read_text(encoding="utf-8")):
                if "text" in entry:
                    parts.append({"type": "text", "text": entry["text"]})
                elif "image" in entry:
                    add("localImage", beside(path, entry["image"], PICTURES))
                else:
                    add("localAudio", beside(path, entry["audio"], SOUNDS))
            continue
        kind = ("localImage" if path.suffix.lower() in PICTURES else
                "localAudio" if path.suffix.lower() in SOUNDS else None)
        if not kind:
            raise ValueError(f"Neither picture nor sound: {path}")
        count += 1
        parts.append({"type": "text", "text": f"Number {count}:"})
        add(kind, with_pause(path, folder) if folder and path.suffix.lower() == ".wav" and path.is_file() else path)
    return parts


def hearing_model(models, sound):
    """Choose the first model that takes what we have."""
    needed = {"text", "image"} | ({"audio"} if sound else set())
    for model in models:
        if needed <= set(model.get("inputModalities") or ()):
            return model["model"]
    raise SystemExit("No model listed here can " + ("hear" if sound else "see") + ". Ask a person to listen, or say that nobody has.")


class Server:
    """One conversation with the app server, a JSON message per line."""
    def __init__(self, command):
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, text=True, encoding="utf-8", bufsize=1)
        self.count = 0

    def send(self, method, params=None):
        self.process.stdin.write(json.dumps({"method": method, **({"params": params} if params else {})}) + "\n")

    def call(self, method, params):
        self.count += 1
        number = self.count
        self.process.stdin.write(json.dumps({"id": number, "method": method, "params": params}) + "\n")
        return next(m for m in self.messages() if m.get("id") == number and "method" not in m)["result"]

    def messages(self):
        for line in self.process.stdout:
            message = json.loads(line)
            if "error" in message:
                raise SystemExit("The service refused: " + json.dumps(message["error"])[:600])
            yield message
        raise SystemExit("The connection ended without an answer")


def ask(question, parts, schema, model, effort, seconds, command=("codex", "app-server")):
    with temporary_directory("senses", private=True) as empty:
        server = Server(command)
        clock = threading.Timer(seconds, server.process.kill)
        clock.start()
        try:
            server.call("initialize", {"clientInfo": {"name": "ask-senses", "version": "1"},
                                       "capabilities": {"experimentalApi": True}})
            server.send("initialized")
            if not model:
                listed = server.call("model/list", {})["data"]
                model = hearing_model(listed, any(p["type"] == "localAudio" for p in parts))
            thread = server.call("thread/start", {"model": model, "cwd": empty, "ephemeral": True,
                                                  "sandbox": "read-only", "approvalPolicy": "never"})["thread"]["id"]
            turn = {"threadId": thread, "effort": effort, "input": [{"type": "text", "text": question}, *parts]}
            if schema:
                turn["outputSchema"] = schema
            server.call("turn/start", turn)
            answer, used = "", 0
            for message in server.messages():
                kind, body = message.get("method"), message.get("params", {})
                if kind == "item/completed" and body["item"].get("type") == "agentMessage":
                    answer = body["item"]["text"]
                elif kind == "thread/tokenUsage/updated":
                    used = body["tokenUsage"]["total"]["totalTokens"]
                elif kind == "turn/completed":
                    if body["turn"].get("status") != "completed" or not answer:
                        raise SystemExit("No answer: " + json.dumps(body["turn"].get("error"))[:600])
                    return answer, model, used
        finally:
            clock.cancel()
            server.process.kill()
            server.process.wait()
            server.process.stdin.close()
            server.process.stdout.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", type=Path, help="pictures, sounds or a scene.json")
    parser.add_argument("--ask", required=True, type=Path, help="text file with the question")
    parser.add_argument("--out", required=True, type=Path, help="new file for the answer")
    parser.add_argument("--schema", type=Path, help="JSON schema the answer has to follow")
    parser.add_argument("--model", help="model to use instead of the first that fits")
    parser.add_argument("--effort", default="medium")
    parser.add_argument("--seconds", type=float, default=180, help="give up after this time")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new output file")
    try:
        schema = json.loads(args.schema.read_text(encoding="utf-8")) if args.schema else None
        with temporary_directory("senses", private=True) as folder:
            answer, model, used = ask(args.ask.read_text(encoding="utf-8"), items_of(args.files, folder),
                                      schema, args.model, args.effort, args.seconds)
    except (ValueError, KeyError) as problem:
        parser.error(str(problem))
    except FileNotFoundError as problem:
        raise SystemExit(f"Not found: {problem.filename}")
    args.out.write_text(answer, encoding="utf-8")
    print(f"{model}, {used} tokens, {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
