#!/usr/bin/env python3
"""Record a person playing, talking and pointing, then turn it into a report.

  playtest.py serve --game WEB_BUILD --out SESSIONS      play in the browser, record locally
  playtest.py serve --out SESSIONS --capture window      any other game, shared as a window
  playtest.py report SESSION                             join words, places and pictures

The server only listens on this computer. Everything recorded stays in the session folder.
"""
import argparse
import json
import mimetypes
import re
import sys
import threading
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

PAGES = Path(__file__).resolve().parent.parent / "assets" / "playtest"
LIMIT = 32 * 1024 * 1024
SESSION = re.compile(r"\d{8}-\d{6}(-\d+)?")
PICTURE = re.compile(r"moment-\d{2,4}(-marked)?\.jpg")
KINDS = ("change", "keep", "drop")

for kind, end in (("application/wasm", ".wasm"), ("text/javascript", ".js"), ("text/javascript", ".mjs")):
    mimetypes.add_type(kind, end)


# ---------------------------------------------------------------- report

def read_events(folder):
    """Return the events. A half-written last line after a crash is skipped."""
    events = []
    for line in (folder / "events.jsonl").read_text(encoding="utf-8").splitlines():
        try:
            events.append(json.loads(line))
        except ValueError:
            continue
    return events


def read_words(folder):
    path = folder / "transcript.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    return sorted(data["words"], key=lambda word: word["start"])


def say(words, pins=()):
    """Join words and put [n] where the person pointed while speaking."""
    parts, waiting = [], sorted(pins, key=lambda pin: pin["t"])
    for word in words:
        while waiting and waiting[0]["t"] < word["end"]:
            parts.append(f"[{waiting.pop(0)['n']}]")
        parts.append(word["word"].strip())
    parts += [f"[{pin['n']}]" for pin in waiting]
    return " ".join(parts)


def unclear(words):
    known = [word["probability"] for word in words if word.get("probability") is not None]
    return bool(known) and sum(known) / len(known) < 0.6


def latest(entries, time):
    found = None
    for entry in entries:
        if entry["t"] > time:
            break
        found = entry
    return found


def sentences(words, gap=0.8):
    """Split at the end of a sentence or at a pause."""
    found = []
    for word in words or []:
        if found and word["start"] - found[-1][-1]["end"] < gap and found[-1][-1]["word"][-1:] not in ".?!":
            found[-1].append(word)
        else:
            found.append([word])
    return found


def build_items(events, words, frames, pause=2.5):
    """Return one item per pointed moment and one per remark made while playing."""
    session = next((event for event in events if event["type"] == "start"), {})

    def identity(event):
        # A running game can switch variants or load a different package between remarks.
        event = event or {}
        state = event.get("state")
        state = state if isinstance(state, dict) else {}
        return {key: state.get(key) or event.get(key) or session.get(key, "") for key in ("build", "variant")}

    states = [event for event in events if event["type"] == "state"]
    moments = {}
    for event in events:
        kind = event["type"]
        if kind == "moment":
            moments[event["id"]] = {**event, "end": None, "pins": {}, "note": "", "spoken": []}
        elif event.get("moment") in moments:
            moment = moments[event["moment"]]
            if kind == "pin":
                moment["pins"][event["n"]] = event
            elif kind == "undo":
                moment["pins"].pop(event["n"], None)
            elif kind == "moment_end":
                moment["end"], moment["note"] = event["t"], event.get("note", "")
    last = max([event["t"] for event in events] + [word["end"] for word in words or []] or [0])
    finished = {key for key, moment in moments.items() if moment["end"] is not None}
    for moment in moments.values():
        moment["end"] = last if moment["end"] is None else moment["end"]

    # A sentence stays whole and belongs to the moment it shares the most time with.
    free, spoken_all = [], sentences(words)
    for sentence in spoken_all:
        start, end = sentence[0]["start"], sentence[-1]["end"]
        shared = [(min(end, m["end"] + 0.3) - max(start, m["t"] - 0.3), key) for key, m in moments.items()]
        best = max(shared, default=(0, None))
        if best[0] > 0:
            moments[best[1]]["spoken"].append(sentence)
        elif free and start - free[-1][-1]["end"] < pause and not any(
                free[-1][-1]["end"] <= m["t"] <= start for m in moments.values()):
            free[-1].extend(sentence)
        else:
            free.append(list(sentence))

    items = []
    for key, moment in moments.items():
        spoken = [word for sentence in moment["spoken"] for word in sentence]
        pins = [moment["pins"][n] for n in sorted(moment["pins"])]
        if words is not None and key in finished and not (spoken or pins or moment["note"]):
            continue  # opened and closed again without saying anything
        start = min([moment["t"]] + [word["start"] for word in spoken[:1]])
        earlier = [s for s in spoken_all if moment["t"] - 6 <= s[-1]["end"] <= start]
        items.append({
            "id": f"P{key}", "t": moment["t"], "start": start, **identity(moment),
            "end": max([moment["end"]] + [word["end"] for word in spoken[-1:]]),
            "words": say(spoken, pins), "said_before": say([word for s in earlier for word in s]),
            "unclear": unclear(spoken), "note": moment["note"], "state": moment.get("state"),
            "frozen": moment.get("frozen", False), "pins": pins,
            "picture": f"moment-{key:02d}-marked.jpg" if key in finished else f"moment-{key:02d}.jpg",
            "before": [name for t, name in frames if moment["t"] - 2.5 <= t < moment["t"]][-4:],
        })
    for number, spoken in enumerate(free, 1):
        start, end = spoken[0]["start"], spoken[-1]["end"]
        state = latest(states, end)
        near = [name for t, name in frames if t <= end]
        items.append({
            "id": f"S{number}", "t": start, "start": start, "end": end, "words": say(spoken), "said_before": "",
            "unclear": unclear(spoken), "note": "", "state": state and state.get("state"), "frozen": False, **identity(state),
            "pins": [], "picture": near[-1] if near else None,
            "before": [name for t, name in frames if start - 2.5 <= t < end][:-1][-4:],
        })
    return sorted(items, key=lambda item: item["t"])


def frame_list(folder):
    frames = []
    for path in (folder / "frames").glob("*.jpg"):
        if path.stem.isdigit():
            frames.append((int(path.stem) / 1000, f"frames/{path.name}"))
    return sorted(frames)


def clock(seconds):
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def one_line(value):
    return " ".join(str(value).split())


def details(value):
    if not value:
        return ""
    if isinstance(value, dict):
        if value.get("label") == value.get("object"):
            value = {key: item for key, item in value.items() if key != "label"}
        return " · ".join(f"{key} {one_line(json.dumps(item, ensure_ascii=False))}"
                          for key, item in value.items() if item not in (None, "", [], {}))
    return one_line(value)


def item_lines(item):
    lines = [f"### {item['id']} · {clock(item['t'])}", ""]
    for key in ("build", "variant"):
        if item.get(key):
            lines.append(f"**{key.title()}:** {one_line(item[key])}  ")
    if item.get("correction"):
        lines.append(f"**Corrected by the player:** {one_line(item['correction'])}  ")
    if item["words"] or item.get("audio", True):
        lines.append(f"**Words:** {one_line(item['words']) or '(nothing recognized)'}  ")
    if item["unclear"]:
        lines.append("**Unclear recognition.** Ask before acting on it.  ")
    if item["said_before"]:
        lines.append(f"**Said just before:** {one_line(item['said_before'])}  ")
    if item["note"]:
        lines.append(f"**Typed note:** {one_line(item['note'])}  ")
    for pin in item["pins"]:
        shape = "circled" if pin.get("points") else "pointed at"
        lines.append(f"**[{pin['n']}]** {shape} {pin['x']:.3f}, {pin['y']:.3f} · "
                     f"{details(pin.get('hit')) or 'object unknown, use the picture'}  ")
    state = item["state"]
    if isinstance(state, dict):
        state = {key: value for key, value in state.items() if key not in ("build", "variant")}
    if state:
        lines.append(f"**Situation:** {details(state)}  ")
    if item["id"].startswith("P") and not item["frozen"]:
        lines.append("**Picture only.** The game may have continued while the player pointed.  ")
    if item["picture"]:
        lines += ["", f"![{item['id']}]({item['picture']})"]
    if item["before"]:
        lines += ["", "Just before: " + ", ".join(f"[{i}]({name})" for i, name in enumerate(item["before"], 1))]
    return lines + [""]


def write_report(folder):
    folder = Path(folder)
    events = read_events(folder)
    start = next((event for event in events if event["type"] == "start"), {})
    audio = start.get("voice") != "off" and start.get("microphone", "on") == "on"
    words = read_words(folder)
    if not audio and words is None:
        words = []
    items = build_items(events, words, frame_list(folder))
    review = {}
    if (folder / "review.json").exists():
        review = json.loads((folder / "review.json").read_text(encoding="utf-8"))
    for item in items:
        item["audio"] = audio
        verdict = review.get(item["id"], {})
        item["kind"] = verdict.get("kind") if review else None
        item["top"] = bool(verdict.get("top"))
        item["correction"] = verdict.get("text", "")
    lines = [f"# Playtest {folder.name}", ""]
    if start.get("question"):
        lines += [f"**Question:** {one_line(start['question'])}", ""]
    for key in ("build", "variant"):
        if start.get(key):
            lines += [f"**Session {key} (fallback):** {one_line(start[key])}", ""]
    lines += ["Exact words and pointed places. No causes or solutions are inferred here.", ""]
    if words is None:
        lines += ["**Speech is not transcribed yet.** Words are missing.", ""]
    if not any(event["type"] == "end" for event in events):
        lines += ["**The session ended without a normal finish.** Everything saved until then is included.", ""]
    if not review:
        lines += ["**Not yet confirmed by the player.**", ""]
        groups = [("Remarks", items)]
    else:
        groups = [
            ("Most important to the player", [i for i in items if i["top"] and i["kind"] == "change"]),
            ("Also to change", [i for i in items if not i["top"] and i["kind"] == "change"]),
            ("Keep as it is", [i for i in items if i["kind"] == "keep"]),
            ("Not confirmed", [i for i in items if i["kind"] is None]),
        ]
    for title, group in groups:
        if group:
            lines += [f"## {title}", ""]
            for item in group:
                lines += item_lines(item)
    dropped = sum(item["kind"] == "drop" for item in items)
    if dropped:
        lines += [f"{dropped} remarks were withdrawn by the player.", ""]
    if not items:
        lines += ["No remarks were found.", ""]
    (folder / "report.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    (folder / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return items


# ---------------------------------------------------------------- server

class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def __init__(self, *args, config, out, isolated, **kwargs):
        self.config, self.out, self.isolated = config, out, isolated
        super().__init__(*args, **kwargs)

    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        if self.isolated:
            self.send_header("Cross-Origin-Opener-Policy", "same-origin")
            self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        for end, name in ((".gz", "gzip"), (".br", "br")):
            if urlsplit(self.path).path.endswith(end):
                self.send_header("Content-Encoding", name)
        super().end_headers()

    def guess_type(self, path):
        return super().guess_type(re.sub(r"\.(gz|br)$", "", str(path)))

    def allowed(self):
        """Refuse other websites, also when they point their own name at this computer."""
        port = self.server.server_address[1]
        own = {f"{name}:{port}" for name in ("localhost", "127.0.0.1")}
        origin = self.headers.get("Origin")
        if self.headers.get("Host") in own and (origin is None or urlsplit(origin).netloc in own):
            return True
        self.close_connection = True  # an unread body would be taken for the next request
        self.reply({"error": "Only pages of this server are allowed"}, 403)
        return False

    def reply(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send(self, path):
        if not path.is_file():
            return self.reply({"error": "Not found"}, 404)
        body = path.read_bytes()
        kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text/") else ""))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def session(self, name):
        folder = self.out / name
        return folder if SESSION.fullmatch(name) and folder.is_dir() else None

    def do_HEAD(self):
        if self.allowed():
            super().do_HEAD()

    def do_GET(self):
        if not self.allowed():
            return
        parts = unquote(urlsplit(self.path).path).strip("/").split("/")
        if parts[0] != "playtest":
            if self.directory is None or not self.config["entry"]:
                return self.reply({"error": "No web build is served. Open /playtest/"}, 404)
            return super().do_GET()
        rest = parts[1:]
        if not rest:
            if not urlsplit(self.path).path.endswith("/"):  # the page uses relative links
                self.send_response(302)
                self.send_header("Location", "/playtest/")
                self.send_header("Content-Length", "0")
                return self.end_headers()
            return self.send(PAGES / "recorder.html")
        if rest == ["config"]:
            return self.reply(self.config)
        if len(rest) == 1 and rest[0] in ("recorder.js", "review.html"):
            return self.send(PAGES / rest[0])
        if len(rest) >= 3 and rest[0] == "sessions":
            folder = self.session(rest[1])
            if folder:
                path = (folder / "/".join(rest[2:])).resolve()
                if folder.resolve() in path.parents:
                    return self.send(path)
        return self.reply({"error": "Not found"}, 404)

    def do_POST(self):
        if not self.allowed():
            return
        size = int(self.headers.get("Content-Length") or 0)
        if size > LIMIT:
            self.close_connection = True
            return self.reply({"error": "Too large"}, 413)
        body = self.rfile.read(size)
        url = urlsplit(self.path)
        query = {key: values[0] for key, values in parse_qs(url.query).items()}
        parts = url.path.strip("/").split("/")
        if parts == ["playtest", "api", "start"]:
            return self.reply({"session": new_session(self.out)})
        folder = self.session(parts[2]) if len(parts) == 4 and parts[:2] == ["playtest", "api"] else None
        if not folder:
            return self.reply({"error": "Unknown session"}, 404)
        try:
            with self.server.lock:
                save(folder, parts[3], query, body)
        except (ValueError, KeyError, TypeError) as error:
            return self.reply({"error": str(error)}, 400)
        return self.reply({"ok": True})


def new_session(out):
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for number in range(1, 100):
        name = stamp if number == 1 else f"{stamp}-{number}"
        try:
            (out / name / "frames").mkdir(parents=True)
            return name
        except FileExistsError:
            continue
    raise OSError("Could not create a session folder")


def save(folder, what, query, body):
    if what == "event":
        event = json.loads(body)
        if not isinstance(event.get("type"), str) or not isinstance(event.get("t"), (int, float)):
            raise ValueError("An event needs a type and a time")
        with open(folder / "events.jsonl", "a", encoding="utf-8") as file:
            file.write(json.dumps(event, ensure_ascii=False) + "\n")
        if event["type"] == "end" and event.get("reviewReady"):
            write_report(folder)
    elif what == "audio":
        # A retry after a lost answer must not append the same piece twice.
        done = folder / "audio.next"
        expected = int(done.read_text()) if done.exists() else 0
        number = int(query["n"])
        if number < expected:
            return
        if number > expected:
            raise ValueError(f"Audio piece {expected} is missing")
        with open(folder / "audio.webm", "ab") as file:
            file.write(body)
        done.write_text(str(number + 1))
    elif what == "frame":
        (folder / "frames" / f"{int(query['t']):08d}.jpg").write_bytes(body)
    elif what == "picture":
        if not PICTURE.fullmatch(query["name"]):
            raise ValueError("Unexpected picture name")
        (folder / query["name"]).write_bytes(body)
    elif what == "review":
        review = json.loads(body)
        if not all(isinstance(v, dict) and v.get("kind") in KINDS for v in review.values()):
            raise ValueError("Each verdict needs change, keep or drop")
        (folder / "review.json").write_text(json.dumps(review, ensure_ascii=False, indent=1), encoding="utf-8")
        write_report(folder)
    else:
        raise ValueError("Unknown kind of data")


def make_server(args):
    game = Path(args.game).resolve() if args.game else None
    entry = args.entry if game else ""
    if args.capture != "window":
        if not game or not (game / urlsplit(entry).path).is_file():
            raise SystemExit("--game must name the folder of the web build with its start page. "
                             "For other games use --capture window.")
    labels = json.loads(Path(args.labels).read_text(encoding="utf-8")) if args.labels else {}
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    config = {"entry": entry, "key": args.key, "padButton": args.pad_button, "capture": args.capture, "voice": args.voice,
              "frameMs": args.frame_ms, "question": args.question, "build": args.build,
              "variant": args.variant, "labels": labels}
    handler = partial(Handler, config=config, out=out, isolated=args.isolated,
                      directory=str(game or PAGES))
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    server.daemon_threads = True
    server.lock = threading.Lock()
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve", help="play and record")
    serve.add_argument("--game", help="folder of the web build")
    serve.add_argument("--entry", default="index.html", help="start page, with ?switches if needed")
    serve.add_argument("--out", required=True, help="folder for recordings, outside version control")
    serve.add_argument("--port", type=int, default=8765)
    serve.add_argument("--key", default="F8", help="key that starts and ends pointing")
    serve.add_argument("--pad-button", type=int, help="gamepad button number with the same effect")
    serve.add_argument("--capture", choices=("canvas", "tab", "window"), default="canvas",
                       help="canvas: one drawing surface. tab: interface made of page elements. "
                            "window: any program")
    serve.add_argument("--voice", choices=("pointing", "always", "off"), default="pointing",
                       help="pointing: record during feedback. always: think aloud during play. "
                            "off: point and type without microphone access")
    serve.add_argument("--frame-ms", type=int, default=500, help="time between small pictures")
    serve.add_argument("--question", default="", help="what this session should answer")
    serve.add_argument("--build", default="", help="package ID if the running game supplies none")
    serve.add_argument("--variant", default="", help="variant if the running game supplies none")
    serve.add_argument("--labels", help="JSON file with interface texts in the player's language")
    serve.add_argument("--isolated", action="store_true", help="send the headers that threaded builds need")
    report = commands.add_parser("report", help="write report.md and report.json")
    report.add_argument("session", type=Path)
    args = parser.parse_args(argv)
    if args.command == "report":
        if not (args.session / "events.jsonl").is_file():
            raise SystemExit(f"No recorded session in {args.session}")
        items = write_report(args.session)
        print(f"{len(items)} remarks: {args.session / 'report.md'}")
        return 0
    server = make_server(args)
    print(f"Play and record: http://localhost:{server.server_address[1]}/playtest/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
