"""Measure nontransparent pixels inside supplied sprite cells. Read only."""
import argparse
import json
from pathlib import Path
import sys


def grid(width, height, columns, rows):
    if min(columns, rows) < 1 or width % columns or height % rows:
        raise ValueError("The grid must divide the image exactly. Supply explicit cells otherwise.")
    w, h = width // columns, height // rows
    for r in range(rows):
        for c in range(columns):
            yield [f"r{r+1}c{c+1}", c*w, r*h, w, h]


def measure(alpha, cells):
    bounds, issues, seen = {}, [], set()
    for n, cell in enumerate(cells, 1):
        if not isinstance(cell, list) or len(cell) != 5:
            raise ValueError(f"Cell {n} needs [id, x, y, width, height].")
        key, x, y, w, h = cell
        if key is not None:
            if not isinstance(key, str) or not key.strip():
                raise ValueError(f"Cell {n} needs a string ID or null for a planned blank.")
            if key in seen:
                issues.append(f"Cell {n} duplicates {key}.")
                continue
            seen.add(key)
        if (any(type(v) is not int for v in cell[1:]) or min(x, y) < 0 or
                min(w, h) < 1 or x+w > alpha.width or y+h > alpha.height):
            issues.append(f"Cell {n} has invalid source coordinates.")
            continue
        box = alpha.crop((x, y, x+w, y+h)).getbbox()
        if key is None:
            if box:
                issues.append(f"Planned blank cell {n} contains visible pixels.")
        elif not box:
            issues.append(f"{key} is empty.")
        else:
            left, top, right, bottom = box
            bounds[key] = [x+left, y+top, right-left, bottom-top]
            if left == 0 or top == 0 or right == w or bottom == h:
                issues.append(f"{key} touches a cell edge. Check padding and clipping.")
    if not seen:
        raise ValueError("Supply at least one named sprite.")
    return {"bounds": bounds, "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image")
    parser.add_argument("--min-alpha", type=int, default=1, help="Minimum opacity to count, from 1 to 255 (default 1).")
    layout = parser.add_mutually_exclusive_group(required=True)
    layout.add_argument("--grid", nargs=2, type=int, metavar=("COLUMNS", "ROWS"))
    layout.add_argument("--cells",
                        help="JSON array of [id, x, y, width, height] cells, or - for stdin.")
    args = parser.parse_args()
    if not 1 <= args.min_alpha <= 255:
        parser.error("--min-alpha must be between 1 and 255.")
    try:
        from PIL import Image
    except ImportError:
        parser.error("Pillow is required. Use the project importer if unavailable.")
    try:
        with Image.open(args.image) as image:
            alpha = image.convert("RGBA").getchannel("A")
        if alpha.getextrema()[0] == 255:
            raise ValueError("The source has no transparency.")
        if args.min_alpha > 1:
            alpha = alpha.point(lambda value: 255 if value >= args.min_alpha else 0)
        if args.grid:
            cells = grid(*alpha.size, *args.grid)
        else:
            cells = json.load(sys.stdin) if args.cells == "-" else json.loads(Path(args.cells).read_text(encoding="utf-8"))
            if not isinstance(cells, list):
                raise ValueError("Expected an array of cells.")
        result = measure(alpha, cells)
    except (ValueError, OSError, Image.DecompressionBombError) as error:
        parser.error(str(error))
    print(json.dumps({"min_alpha": args.min_alpha, **result}))
    return 1 if result["issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
