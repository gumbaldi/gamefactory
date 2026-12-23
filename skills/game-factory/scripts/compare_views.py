# Parts adapted from skills/blender-image-to-3d/scripts/compose_review.py (masks and compare sheet)
# Repository: https://github.com/majidmanzarpour/blender-game-skills
# Commit: f5a1a73aad4a75911185df76dcafd60b1a506c6d
#
# MIT License
#
# Copyright (c) 2026 Majid Manzarpour
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Compare rendered views with the views of a drawn model sheet.

python3 compare_views.py JOB.json --out DIR [--renders DIR_FROM_render_views]

Without --renders it only cuts the reference views and their masks (to choose ground rows).
The job file is described in render_views.py. Needs Pillow.

Per view, DIR gets ref_<name>.png (cut reference), mask_<name>.png and, with renders,
compare_<name>.png (reference, render, overlay). DIR/compare.json holds the numbers:
  size        model size against dimensions_m, from the 3D bounding box
  overlap     shared area / combined area of the two silhouettes, 0 to 1
  stretch     how far the drawing was scaled per axis to get the real proportions (1 = none)
  pieces      separate parts of the reference mask; more than 1 often means leftover background

Exit codes: 0 measured (a poor overlap is still 0: judge the numbers), 2 bad input,
3 Pillow missing, 5 a view is unreliable or empty (it gets no overlap).
"""
import argparse
import json
from pathlib import Path
import sys

from render_views import (BAD_INPUT, MISSING_DEPENDENCY, OK, UNRELIABLE, VIEWS, Failure,
                          read_json)

try:
    from PIL import Image, ImageChops, ImageDraw
except ImportError:
    Image = None

GREY = (110, 110, 110, 255)
MINIMUM_AREA = 0.01  # share of the picture below which a mask counts as nearly empty
SPECK = 10  # pixels; smaller separate parts are dirt, not the object


def open_image(path, mode="RGBA"):
    try:
        with Image.open(path) as image:
            return image.convert(mode)
    except (OSError, ValueError) as error:
        raise Failure(BAD_INPUT, "cannot read picture %s: %s" % (path, error))


def binary(image, threshold):
    return image.point(lambda v: 255 if v > threshold else 0)


def drawn_mask(crop, tolerance):
    """Object mask of a cut view: by alpha, or by distance from the border colour."""
    alpha = crop.getchannel("A")
    if alpha.getextrema()[0] < 250:
        return binary(alpha, 127)
    rgb = crop.convert("RGB")
    w, h = rgb.size
    border = [rgb.getpixel((x, y)) for x in range(w) for y in (0, h - 1)]
    border += [rgb.getpixel((x, y)) for x in (0, w - 1) for y in range(h)]
    background = tuple(sorted(c[i] for c in border)[len(border) // 2] for i in range(3))
    r, g, b = ImageChops.difference(rgb, Image.new("RGB", rgb.size, background)).split()
    return binary(ImageChops.lighter(ImageChops.lighter(r, g), b), tolerance)


def fill_holes(mask):
    """Everything the background cannot reach from the picture border is object."""
    padded = Image.new("L", (mask.width + 2, mask.height + 2), 0)
    padded.paste(mask, (1, 1))
    ImageDraw.floodfill(padded, (0, 0), 128)
    return padded.point(lambda v: 0 if v == 128 else 255).crop((1, 1, mask.width + 1, mask.height + 1))


def remove_specks(mask):
    """Delete stray dots; return the number of parts that remain."""
    rest, count = mask.copy(), 0
    while rest.getbbox():
        left, top, right, _ = rest.getbbox()
        x = next(x for x in range(left, right) if rest.getpixel((x, top)))
        before = rest.copy()
        ImageDraw.floodfill(rest, (x, top), 0)
        part = ImageChops.difference(before, rest)
        if part.histogram()[255] < SPECK:
            mask.paste(0, (0, 0), part)
        else:
            count += 1
    return count


def doubt(mask):
    box = mask.getbbox()
    if not box or mask.histogram()[255] < MINIMUM_AREA * mask.width * mask.height:
        return "mask is empty or nearly empty"
    if box[0] == 0 or box[1] == 0 or box[2] == mask.width or box[3] == mask.height:
        return "mask touches the picture edge"
    return None


def whole_numbers(values, count):
    return (isinstance(values, list) and len(values) == count
            and all(type(v) is int for v in values))


def check_job(job):
    dimensions = job.get("dimensions_m")
    if not isinstance(dimensions, dict) or not all(
            type(dimensions.get(k)) in (int, float) and dimensions[k] > 0
            for k in ("length", "width", "height")):
        raise Failure(BAD_INPUT, "dimensions_m needs length, width and height above 0")
    if not isinstance(job.get("sheet"), str):
        raise Failure(BAD_INPUT, "sheet must name the model sheet file")
    views = job.get("views")
    if not isinstance(views, dict) or not views:
        raise Failure(BAD_INPUT, "views must hold at least one view")
    for name, view in views.items():
        if Path(name).name != name or not isinstance(view, dict):
            raise Failure(BAD_INPUT, "view %r: the name must be a file name, the value an object" % name)
        if view.get("direction") not in VIEWS:
            raise Failure(BAD_INPUT, "view %s: direction must be one of %s" % (name, ", ".join(VIEWS)))
        if not whole_numbers(view.get("box"), 4):
            raise Failure(BAD_INPUT, "view %s: box must be [left, top, right, bottom]" % name)
        if "ground_row" in view and type(view["ground_row"]) is not int:
            raise Failure(BAD_INPUT, "view %s: ground_row must be a whole number" % name)
        if type(view.get("tolerance", 40)) is not int:
            raise Failure(BAD_INPUT, "view %s: tolerance must be a whole number" % name)
        points = view.get("front_points")
        allowed = {"left": ("left", "right"), "right": ("left", "right"),
                   "top": ("left", "right", "up", "down")}.get(view["direction"], ())
        if points is not None and points not in allowed:
            raise Failure(BAD_INPUT, "view %s: front_points %r is not possible for this direction"
                          % (name, points))


def cut_view(sheet, view, folder, name):
    """Return the cut reference and its mask, both in the orientation of the drawing."""
    left, top, right, bottom = view["box"]
    if not (0 <= left < right <= sheet.width and 0 <= top < bottom <= sheet.height):
        raise Failure(BAD_INPUT, "view %s: box lies outside the sheet %dx%d" % (name, *sheet.size))
    crop = sheet.crop((left, top, right, bottom))
    if view.get("mask"):
        mask = open_image(folder / view["mask"], "L")
        if mask.size == sheet.size:
            mask = mask.crop((left, top, right, bottom))
        elif mask.size != crop.size:
            raise Failure(BAD_INPUT, "view %s: mask must have the size of the sheet or the box" % name)
        mask = binary(mask, 127)
    else:
        mask = drawn_mask(crop, view.get("tolerance", 40))
    if "ground_row" in view:
        row = view["ground_row"] - top
        if not 0 < row <= crop.height:
            raise Failure(BAD_INPUT, "view %s: ground_row lies outside the box" % name)
        mask.paste(0, (0, row, mask.width, mask.height))
    return crop, fill_holes(mask)


def turn(image, view):
    """Turn the drawing to the orientation of the render."""
    default = "right" if view["direction"] == "right" else "left"
    points = view.get("front_points", default)
    if points == default:
        return image
    flip = Image.Transpose
    if view["direction"] != "top":
        return image.transpose(flip.FLIP_LEFT_RIGHT)
    return image.transpose({"right": flip.ROTATE_180, "up": flip.ROTATE_90,
                            "down": flip.ROTATE_270}[points])


def compare_view(view, crop, mask, render, m_per_px, real, path):
    """Bring both silhouettes to the same metres per pixel, align them and measure."""
    direction = view["direction"]
    real_w = real["width"] if direction in ("front", "back") else real["length"]
    real_h = real["width"] if direction == "top" else real["height"]
    crop, mask = turn(crop, view), turn(mask, view)
    box = mask.getbbox()
    crop, mask = crop.crop(box), mask.crop(box)
    scale_x, scale_y = mask.width / real_w, mask.height / real_h  # drawn pixels per metre
    scale = (scale_x * scale_y) ** 0.5
    size = (max(1, round(real_w * scale)), max(1, round(real_h * scale)))
    mask = binary(mask.resize(size, Image.Resampling.BILINEAR), 127)
    crop = crop.resize(size, Image.Resampling.LANCZOS)

    render_mask = fill_holes(binary(render.getchannel("A"), 127))
    box = render_mask.getbbox()
    model_size = tuple(max(1, round(side * m_per_px * scale))
                       for side in (box[2] - box[0], box[3] - box[1]))
    render_mask = binary(render_mask.crop(box).resize(model_size, Image.Resampling.BILINEAR), 127)
    render = render.crop(box).resize(model_size, Image.Resampling.LANCZOS)

    canvas = (max(size[0], model_size[0]) + 16, max(size[1], model_size[1]) + 16)

    def place(item):  # centred; side views stand on the same ground line
        y = (canvas[1] - item[1]) // 2 if direction == "top" else canvas[1] - 8 - item[1]
        return (canvas[0] - item[0]) // 2, y

    a, b = Image.new("L", canvas, 0), Image.new("L", canvas, 0)
    a.paste(mask, place(size))
    b.paste(render_mask, place(model_size))
    both = ImageChops.darker(a, b)
    overlap = both.histogram()[255] / ImageChops.lighter(a, b).histogram()[255]

    reference_panel = Image.new("RGBA", canvas, GREY)
    reference_panel.paste(crop, place(size), mask)
    render_panel = Image.new("RGBA", canvas, GREY)
    render_panel.paste(render, place(model_size), render)
    overlay = Image.new("RGBA", canvas, GREY)
    overlay.paste((220, 40, 40, 255), (0, 0), a)
    overlay.paste((40, 90, 230, 255), (0, 0), b)
    overlay.paste((225, 225, 225, 255), (0, 0), both)

    labels = ("reference (stretched)", "render", "white both, red ref only, blue render only")
    width = max(canvas[0], 260)
    sheet = Image.new("RGBA", (width * 3 + 16, canvas[1] + 24), (40, 40, 40, 255))
    draw = ImageDraw.Draw(sheet)
    for i, (label, panel) in enumerate(zip(labels, (reference_panel, render_panel, overlay))):
        x = i * (width + 8)
        draw.text((x + 4, 6), label, fill=(230, 230, 230, 255))
        sheet.paste(panel, (x, 24))
    sheet.convert("RGB").save(path)
    return round(overlap, 4), {"x": round(scale / scale_x, 4), "y": round(scale / scale_y, 4)}


def run(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("job")
    parser.add_argument("--out", required=True)
    parser.add_argument("--renders", help="folder written by render_views.py")
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "compare.json").unlink(missing_ok=True)  # never leave an older score behind
    if Image is None:
        raise Failure(MISSING_DEPENDENCY, "Pillow is missing: python3 -m pip install pillow")

    job = read_json(args.job)
    check_job(job)
    folder = Path(args.job).resolve().parent
    real = job["dimensions_m"]
    sheet = open_image(folder / job["sheet"])
    report = {"name": job.get("name"), "views": {}}
    renders = info = None
    if args.renders:
        renders = Path(args.renders)
        info = read_json(renders / "render_info.json")
        if job.get("forward", info.get("forward")) != info.get("forward"):
            raise Failure(BAD_INPUT, "the renders use forward %s, the job file says %s"
                          % (info.get("forward"), job["forward"]))
        report["size"] = {}
        for key, value in info["size_m"].items():
            report["size"][key] = {"model_m": round(value, 4), "real_m": real[key],
                                   "deviation_m": round(value - real[key], 4),
                                   "deviation_percent": round((value / real[key] - 1) * 100, 1)}
            print("%-6s model %.3f m, real %.3f m, deviation %+.1f %%" % (
                key, value, real[key], report["size"][key]["deviation_percent"]))

    unreliable = []
    for name, view in job["views"].items():
        crop, mask = cut_view(sheet, view, folder, name)
        crop.save(out / ("ref_%s.png" % name))
        pieces = remove_specks(mask)
        mask.save(out / ("mask_%s.png" % name))
        (out / ("compare_%s.png" % name)).unlink(missing_ok=True)
        entry = report["views"][name] = {"direction": view["direction"], "pieces": pieces}
        reason = doubt(mask)
        if renders and not reason:
            path = renders / (view["direction"] + ".png")
            if view["direction"] not in info["views"]:
                raise Failure(BAD_INPUT, "view %s was not rendered: %s" % (view["direction"], renders))
            render = open_image(path)
            reason = doubt(binary(render.getchannel("A"), 127))
            if reason:
                reason = "render: " + reason
        entry["reliable"] = not reason
        if reason:
            entry["reason"] = reason
            unreliable.append(name)
            print("%s: UNRELIABLE, no score: %s" % (name, reason))
            continue
        warning = ", %d separate pieces, check the mask" % entry["pieces"] if entry["pieces"] > 1 else ""
        if renders:
            entry["overlap"], entry["stretch"] = compare_view(
                view, crop, mask, render, info["m_per_px"], real, out / ("compare_%s.png" % name))
            print("%s: overlap %.3f, stretch x %.3f y %.3f%s" % (
                name, entry["overlap"], entry["stretch"]["x"], entry["stretch"]["y"], warning))
        else:
            print("%s: mask written%s" % (name, warning))
    (out / "compare.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("report: %s" % (out / "compare.json"))
    return UNRELIABLE if unreliable else OK


if __name__ == "__main__":
    try:
        sys.exit(run(sys.argv[1:]))
    except Failure as failure:
        print("ERROR: %s" % failure, file=sys.stderr)
        sys.exit(failure.code)
