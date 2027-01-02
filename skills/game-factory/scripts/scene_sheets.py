#!/usr/bin/env python3
"""Turn a recorded scene into pictures and sound pieces that a model can look at and listen to.

  scene_sheets.py scene.mp4 OUT
  scene_sheets.py FRAMES_FOLDER OUT --sound scene.wav --fps 30

Writes one picture per second with ten moments on it, each marked with its time, and a piece of
sound for every two seconds. OUT/scene.json lists them in order for ask_senses.py. Needs Pillow.
A video file also needs the av package.
"""
import argparse
import json
from pathlib import Path
import sys
import wave

ACROSS = 5


def sheet(pictures, width):
    """Lay (time, picture) pairs out in rows of five with the time in the corner."""
    from PIL import Image, ImageDraw
    height = round(width * pictures[0][1].height / pictures[0][1].width)
    page = Image.new("RGB", (width * ACROSS, height * -(-len(pictures) // ACROSS)))
    draw = ImageDraw.Draw(page)
    for i, (time, picture) in enumerate(pictures):
        x, y = i % ACROSS * width, i // ACROSS * height
        page.paste(picture.convert("RGB").resize((width, height)), (x, y))
        draw.rectangle((x + width - 62, y, x + width, y + 16), fill="black")
        draw.text((x + width - 56, y + 3), f"{time:.1f} s", fill="white")
    return page


def moments(length, per_second):
    """Times of the pictures to take, in seconds."""
    return [i / per_second for i in range(int(length * per_second + 1e-6))]


def from_folder(folder, fps):
    from PIL import Image
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".png", ".jpg", ".jpeg"))
    if not files:
        raise SystemExit(f"No pictures in {folder}")
    def at(time):
        with Image.open(files[min(round(time * fps), len(files) - 1)]) as picture:
            return picture.copy()
    return len(files) / fps, at


def from_video(path, per_second):
    """Read a video once, keep the needed frames and its sound."""
    try:
        import av
    except ImportError:
        raise SystemExit("Reading a video needs the av package. A folder of frames works without it.")
    kept, sound, rate = [], bytearray(), 24000
    with av.open(str(path)) as source:
        for frame in source.decode(video=0):
            time = frame.time or 0.0
            if time + 1e-6 >= len(kept) / per_second:
                picture = frame.to_image()
                while time + 1e-6 >= len(kept) / per_second:
                    kept.append(picture)
        length = len(kept) / per_second
    with av.open(str(path)) as source:
        if source.streams.audio:
            change = av.AudioResampler(format="s16", layout="mono", rate=rate)
            for frame in source.decode(audio=0):
                for part in change.resample(frame):
                    sound += bytes(part.planes[0])[:part.samples * 2]
            for part in change.resample(None):
                sound += bytes(part.planes[0])[:part.samples * 2]
    if not kept:
        raise SystemExit("No pictures in the video")
    return length, lambda time: kept[min(round(time * per_second), len(kept) - 1)], bytes(sound), (1, 2, rate)


def write(out, length, at, sound, shape, per_second, width, piece):
    out.mkdir(parents=True, exist_ok=False)
    times, items = moments(length, per_second), []
    channels, size, rate = shape or (1, 2, 24000)
    begin = 0
    while begin < length:
        end = min(begin + piece, length)
        items.append({"text": f"From {begin:g} s to {end:g} s: pictures, then the sound of the same stretch."
                      if sound else f"From {begin:g} s to {end:g} s, without sound:"})
        for second in range(begin, begin + piece):
            chosen = [t for t in times if second <= t + 1e-6 < second + 1]
            if chosen:
                name = f"pictures-{second:04d}.jpg"
                sheet([(t, at(t)) for t in chosen], width).save(out / name, quality=88)
                items.append({"image": name})
        step = channels * size
        data = sound[round(begin * rate) * step:round(end * rate) * step]
        if data:
            name = f"sound-{begin:04d}.wav"
            with wave.open(str(out / name), "wb") as target:
                target.setparams((channels, size, rate, 0, "NONE", ""))
                target.writeframes(data)
            items.append({"audio": name})
        begin += piece
    (out / "scene.json").write_text(json.dumps(items, indent=1), encoding="utf-8")
    return items


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scene", type=Path, help="a video or a folder of numbered pictures")
    parser.add_argument("out", type=Path, help="a new folder")
    parser.add_argument("--sound", type=Path, help="WAV file for a folder of pictures")
    parser.add_argument("--fps", type=float, default=30, help="pictures per second in the folder")
    parser.add_argument("--per-second", type=int, default=10, help="pictures to show for each second")
    parser.add_argument("--width", type=int, default=320, help="width of one picture on the sheet")
    parser.add_argument("--piece", type=int, default=2, help="seconds of sound in one piece")
    args = parser.parse_args()
    try:
        import PIL  # noqa: F401
    except ImportError:
        raise SystemExit("The Pillow package is missing in this Python environment.")
    if min(args.fps, args.per_second, args.width, args.piece) <= 0:
        parser.error("Numbers must be above zero")
    if args.out.exists():
        parser.error("Choose a new output folder")
    sound, shape = b"", None
    if args.scene.is_dir():
        length, at = from_folder(args.scene, args.fps)
    elif args.scene.is_file():
        length, at, sound, shape = from_video(args.scene, args.per_second)
    else:
        parser.error("No such scene")
    if args.sound:
        with wave.open(str(args.sound), "rb") as source:
            shape = (source.getnchannels(), source.getsampwidth(), source.getframerate())
            sound = source.readframes(source.getnframes())
    items = write(args.out, length, at, sound, shape, args.per_second, args.width, args.piece)
    print(f"{length:.1f} s, {sum('image' in i for i in items)} sheets, {sum('audio' in i for i in items)} sound pieces, {args.out / 'scene.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
