#!/usr/bin/env python3
"""Show choices with pictures, sounds, videos and texts on a local page. The answer is copied as text."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

PAGE = Path(__file__).resolve().parent.parent / "assets" / "decide" / "page.html"
KINDS = {"one", "many", "text"}
MEDIA = {".png": "image", ".jpg": "image", ".jpeg": "image", ".webp": "image", ".gif": "image", ".svg": "image",
         ".avif": "image", ".wav": "audio", ".mp3": "audio", ".ogg": "audio", ".m4a": "audio", ".flac": "audio",
         ".mp4": "video", ".webm": "video", ".txt": "text", ".md": "text", ".json": "text"}


def media(entry, folder, files):
    """Replace a local path by a number, so that the page can open listed files only."""
    entry = {"file": entry} if isinstance(entry, str) else dict(entry)
    if "url" in entry:
        if not re.match(r"https?://", entry["url"]):
            raise ValueError(f"Use an http address: {entry['url']}")
        return {"kind": "link", "src": entry["url"], "label": entry.get("label", entry["url"])}
    path = (folder / Path(entry["file"]).expanduser()).resolve()
    if not path.is_file():
        raise ValueError(f"Missing file: {path}")
    kind = MEDIA.get(path.suffix.lower())
    if not kind:
        raise ValueError(f"Cannot show this kind of file: {path}")
    label = entry.get("label", "")
    if kind == "text":
        return {"kind": kind, "text": path.read_text(encoding="utf-8"), "label": label}
    files.append(path)
    return {"kind": kind, "src": f"media/{len(files) - 1}", "label": label}


def load(source):
    """Check the description and return what the page needs plus the files it may open."""
    source = Path(source).resolve()
    data = json.loads(source.read_text(encoding="utf-8"))
    files, seen = [], set()
    if not data.get("title") or not data.get("questions"):
        raise ValueError("Give a title and at least one question")
    for question in data["questions"]:
        name = question.get("id")
        if not name or name in seen:
            raise ValueError(f"Every question needs an id of its own: {name}")
        seen.add(name)
        kind = question.setdefault("kind", "one" if question.get("options") else "text")
        if kind not in KINDS:
            raise ValueError(f"Unknown kind in {name}: {kind}")
        options = question.setdefault("options", [])
        if kind != "text" and not options:
            raise ValueError(f"No options in {name}")
        ids = [option.get("id") for option in options]
        if None in ids or len(set(ids)) != len(ids):
            raise ValueError(f"Every option in {name} needs an id of its own")
        for part in [question, *options]:
            part["media"] = [media(entry, source.parent, files) for entry in part.get("media", [])]
    data["source"] = str(source)
    return data, files


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        port = self.server.server_address[1]
        if self.headers.get("Host") not in {f"localhost:{port}", f"127.0.0.1:{port}"}:
            return self.answer(b"Only this computer", "text/plain", 403)
        path = unquote(urlsplit(self.path).path)
        if path == "/":
            return self.answer(PAGE.read_bytes(), "text/html; charset=utf-8")
        try:
            data, files = load(self.server.source)
        except (OSError, ValueError, KeyError, TypeError) as error:
            return self.answer(json.dumps({"error": str(error)}).encode(), "application/json", 500)
        if path == "/data":
            return self.answer(json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")
        number = re.fullmatch(r"/media/(\d+)", path)
        if number and int(number[1]) < len(files):
            file = files[int(number[1])]
            return self.answer(file.read_bytes(), mimetypes.guess_type(file.name)[0] or "application/octet-stream")
        return self.answer(b"Not found", "text/plain", 404)

    def answer(self, body, kind, status=200):
        # Browsers can only jump inside a sound or video if parts can be requested.
        part = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", "")) if status == 200 else None
        total = len(body)
        if part and int(part[1]) < total:
            first, last = int(part[1]), min(int(part[2] or total - 1), total - 1)
            body, status = body[first:last + 1], 206
        self.send_response(status)
        if status == 206:
            self.send_header("Content-Range", f"bytes {first}-{last}/{total}")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


def make_server(source, port=8770):
    load(source)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.source = source
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="JSON file with title and questions")
    parser.add_argument("--port", type=int, default=8770)
    parser.add_argument("--check", action="store_true", help="only check the file")
    args = parser.parse_args(argv)
    try:
        if args.check:
            data, files = load(args.source)
            print(f"{len(data['questions'])} questions, {len(files)} files")
            return 0
        server = make_server(args.source, args.port)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Cannot show the choices: {error}")
    print(f"Choose here: http://localhost:{server.server_address[1]}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
