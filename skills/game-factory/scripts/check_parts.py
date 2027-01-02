# Parts adapted from scripts/check_geometry.py (parts as mesh islands, contact groups,
# surface distance, inside test by ray parity)
# Repository: https://github.com/calebrisc/blender-modeler
# Commit: c8f245982108e2627972768d4311cbe172b58137
#
# MIT License
#
# Copyright (c) 2026 Cale Briscoe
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

"""List parts of a model that do not touch the rest, and compare its size with the fact sheet.

python3 check_parts.py MODEL.glb|MODEL.blend [--job JOB.json [--partial-size]] [--forward +X] [--gap 0.001]
                       [--tolerance 2] [--blender PATH]

A part is one connected piece of mesh, not one object. Vertices at the same place are joined
first, so UV seams and hard edges of a .glb do not split a part. Parts touch when their
surfaces intersect, are at most --gap metres apart, or one lies inside a closed other one.
The main body is the connected group with the largest bounding box diagonal.

With --job the size is compared with dimensions_m (--tolerance in percent) and the parts in
separate_parts may stand apart. The job file is described in render_views.py.
Use --partial-size when only some dimensions are specified. Omitted axes are reported as unchecked.

Exit codes: 0 passed, 2 bad input (also an unknown name in separate_parts), 3 Blender not
found, 4 Blender failed or the model has no mesh, 6 floating parts or wrong size.
"""
import argparse
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))  # Blender does not add it
from scratch import temporary_directory
from render_views import (BAD_INPUT, FORWARD, OK, Failure, blender_failure, check_model,
                          evaluated_meshes, find_blender, load_model, read_json, run_blender)

FINDINGS = 6
WELD = 1e-5  # metres; vertices closer than this are one vertex


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("model")
    parser.add_argument("--job", help="job file; supplies size, forward and separate_parts")
    parser.add_argument("--partial-size", action="store_true",
                        help="allow a job with only one or two known dimensions")
    parser.add_argument("--forward", help="+X, -X, +Y or -Y; overrides the job file; write --forward=-Y")
    parser.add_argument("--gap", type=float, default=0.001, help="largest gap that still touches, metres")
    parser.add_argument("--tolerance", type=float, default=2, help="allowed size deviation, percent")
    parser.add_argument("--blender", help="executable (default: blender-5.2, then blender)")
    args = parser.parse_args(argv)

    model = check_model(args.model)
    if args.partial_size and not args.job:
        raise Failure(BAD_INPUT, "--partial-size requires --job")
    if not (args.gap >= 0 and args.tolerance >= 0):
        raise Failure(BAD_INPUT, "--gap and --tolerance must not be negative")
    job = read_json(args.job) if args.job else {}
    separate = job.get("separate_parts", [])
    if not isinstance(separate, list) or not all(isinstance(n, str) for n in separate):
        raise Failure(BAD_INPUT, "separate_parts must be a list of names")
    real, forward = job.get("dimensions_m"), args.forward or job.get("forward")
    axes = {"length", "width", "height"}
    if args.job:
        if args.partial_size and (not isinstance(real, dict) or not real or not real.keys() <= axes):
            raise Failure(BAD_INPUT, "dimensions_m needs one or more of length, width and height")
        if not isinstance(real, dict) or (not args.partial_size and not axes <= real.keys()):
            raise Failure(BAD_INPUT, "dimensions_m needs length, width and height above 0")
        for key in axes.intersection(real):
            value = real[key]
            if type(value) not in (int, float) or not 0 < value < math.inf:
                raise Failure(BAD_INPUT, "dimensions_m.%s must be a positive finite number" % key)
        if forward not in FORWARD:
            raise Failure(BAD_INPUT, "forward axis must be +X, -X, +Y or -Y, got %r" % forward)

    with temporary_directory("check-parts") as folder:
        result = Path(folder) / "parts.json"
        run = run_blender(find_blender(args.blender), __file__,
                          {"model": str(model), "result": str(result), "gap": args.gap,
                           "separate": separate})
        if run.returncode or not result.is_file():
            raise blender_failure(run)
        report = read_json(result)

    if report["unknown"]:
        raise Failure(BAD_INPUT, "separate_parts names no part: %s\nobjects in the model: %s"
                      % (", ".join(report["unknown"]), ", ".join(report["objects"])))
    failed = bool(report["floating"])
    print("%d parts; main body: the group with the largest diagonal, %d parts, %.3f m"
          % (report["parts"], report["main"]["parts"], report["main"]["diagonal"]))
    for group in report["floating"]:
        print("FLOATING %s of %d, gap %.1f mm from %s to %s" % (
            "group" if len(group["members"]) > 1 else "part", len(group["members"]),
            group["gap"] * 1000, group["from"], group["to"]))
        for member in group["members"]:
            print("    %s at centre (%.3f, %.3f, %.3f)" % (member["name"], *member["centre"]))
    if not report["floating"]:
        print("parts: passed")

    if not args.job:
        print("size: NOT CHECKED (no --job)")
    else:
        along = next(i for i, v in enumerate(FORWARD[forward]) if v)
        size = report["size"]
        for key, value in (("length", size[along]), ("width", size[1 - along]), ("height", size[2])):
            if key not in real:
                print("size %-6s NOT CHECKED: model %.3f m, no target" % (key, value))
                continue
            percent = (value / real[key] - 1) * 100
            wrong = abs(percent) > args.tolerance + 1e-6
            failed |= wrong
            print("size %-6s %s: model %.3f m, real %.3f m, deviation %+.1f %% (allowed %g %%)" % (
                key, "WRONG" if wrong else "passed", value, real[key], percent, args.tolerance))
    status = "FAILED" if failed else "PASSED"
    if args.partial_size and len(real) < len(axes):
        status += " (partial size check)"
    elif not args.job and not failed:
        status += " (parts only)"
    print(status)
    return FINDINGS if failed else OK


# Inside Blender

def split_parts(name, mesh, matrix):
    """Connected pieces of one mesh as (vertex positions, polygons)."""
    from mathutils.kdtree import KDTree

    points = [matrix @ v.co for v in mesh.vertices]
    tree = KDTree(len(points))
    for i, point in enumerate(points):
        tree.insert(point, i)
    tree.balance()
    weld = [None] * len(points)
    for i, point in enumerate(points):
        if weld[i] is None:
            for _, j, _ in tree.find_range(point, WELD):
                if weld[j] is None:
                    weld[j] = i
    parent = list(range(len(points)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    polygons = [[weld[v] for v in polygon.vertices] for polygon in mesh.polygons]
    for polygon in polygons:
        for v in polygon[1:]:
            parent[root(v)] = root(polygon[0])
    pieces = {}
    for polygon in polygons:
        pieces.setdefault(root(polygon[0]), []).append(polygon)
    for polygons in pieces.values():
        used = sorted({v for polygon in polygons for v in polygon})
        index = {v: i for i, v in enumerate(used)}
        yield [points[v] for v in used], [[index[v] for v in polygon] for polygon in polygons]


class Part:
    def __init__(self, name, points, polygons):
        import numpy
        from mathutils.bvhtree import BVHTree

        self.object = self.name = name
        self.points = points
        self.tree = BVHTree.FromPolygons(points, polygons)
        array = numpy.array(points)
        self.low, self.high = array.min(0), array.max(0)
        uses = {}
        for polygon in polygons:
            for a, b in zip(polygon, polygon[1:] + polygon[:1]):
                key = (min(a, b), max(a, b))
                uses[key] = uses.get(key, 0) + 1
        self.closed = all(count % 2 == 0 for count in uses.values())
        self.edges = array[numpy.array(list(uses))]  # (edges, 2 ends, xyz)


def box_gap(low_a, high_a, low_b, high_b):
    import numpy
    gap = numpy.maximum(numpy.maximum(low_a - high_b, low_b - high_a), 0)
    return float((gap * gap).sum()) ** 0.5


def segment_distance(p, q):
    """Smallest distance between segment pairs; p and q have the shape (pairs, 2, 3)."""
    import numpy
    u, v, w = p[:, 1] - p[:, 0], q[:, 1] - q[:, 0], p[:, 0] - q[:, 0]
    a, b, c = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1)
    d, e = (u * w).sum(1), (v * w).sum(1)
    a, c = numpy.maximum(a, 1e-20), numpy.maximum(c, 1e-20)
    denominator = a * c - b * b
    s = numpy.where(denominator > 1e-12 * a * c,
                    (b * e - c * d) / numpy.maximum(denominator, 1e-30), 0).clip(0, 1)
    t = ((b * s + e) / c).clip(0, 1)
    s = ((b * t - d) / a).clip(0, 1)
    difference = w + u * s[:, None] - v * t[:, None]
    return float(numpy.sqrt((difference * difference).sum(1).min()))


def distance(a, b, limit):
    """Distance between two surfaces that do not intersect, or limit if it is not smaller.

    The closest points are a vertex and a surface, or two edges. Vertices alone would miss
    large faces and crossed bars."""
    best = limit
    for source, target in ((a, b), (b, a)):
        for point in source.points:
            found = target.tree.find_nearest(point, best)
            if found[0] is not None:
                best = min(best, found[3])
    near = []
    for one, other in ((a, b), (b, a)):
        low, high = one.edges.min(1), one.edges.max(1)
        keep = ((low <= other.high + best) & (high >= other.low - best)).all(1)
        near.append((one.edges[keep], low[keep], high[keep]))
    (edges_a, low_a, high_a), (edges_b, low_b, high_b) = near
    for start in range(0, len(edges_a), 256):
        part = slice(start, start + 256)
        first, second = ((low_a[part, None] <= high_b[None] + best)
                         & (high_a[part, None] >= low_b[None] - best)).all(2).nonzero()
        if len(first):
            best = min(best, segment_distance(edges_a[part][first], edges_b[second]))
    return best


def inside(inner, outer):
    """Whether a part that does not intersect outer lies within it (ray parity, 2 of 3 rays)."""
    from mathutils import Vector
    if not (outer.closed and (inner.low >= outer.low).all() and (inner.high <= outer.high).all()):
        return False
    votes = 0
    for direction in ((0.0123, 0.0071, 1.0), (-0.0093, 0.0157, -1.0), (0.577, 0.5953, 0.5587)):
        ray, origin, hits = Vector(direction).normalized(), inner.points[0], 0
        for _ in range(1000):
            hit = outer.tree.ray_cast(origin, ray)[0]
            if hit is None:
                break
            hits += 1
            origin = hit + ray * WELD
        votes += hits % 2
    return votes >= 2


def touching(a, b, gap):
    if box_gap(a.low, a.high, b.low, b.high) > gap:
        return False
    limit = gap + 1e-6  # tolerance of single precision coordinates
    return bool(a.tree.overlap(b.tree)) or distance(a, b, limit) < limit or inside(a, b) or inside(b, a)


def load_parts(bpy):
    found = {}
    for name, mesh, matrix in evaluated_meshes(bpy):
        found.setdefault(name, []).extend(split_parts(name, mesh, matrix))
    parts = []
    for name, pieces in sorted(found.items()):
        made = [Part(name, *piece) for piece in pieces]
        made.sort(key=lambda p: tuple(((p.low + p.high) / 2).round(4)))
        if len(made) > 1:
            for number, part in enumerate(made, 1):
                part.name = "%s#%d" % (name, number)
        parts += made
    return parts


def check(order):
    import bpy
    import numpy

    load_model(bpy, order["model"])
    parts = load_parts(bpy)
    if not parts:
        raise RuntimeError("the model has no mesh faces")
    names = {p.name for p in parts} | {p.object for p in parts} | {p.object + "#1" for p in parts}
    separate = set(order["separate"])
    declared = [p.object in separate or p.name in separate
                or (p.name == p.object and p.name + "#1" in separate) for p in parts]

    groups = list(range(len(parts)))

    def root(i):
        while groups[i] != i:
            groups[i] = groups[groups[i]]
            i = groups[i]
        return i

    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            if root(i) != root(j) and touching(parts[i], parts[j], order["gap"]):
                groups[root(i)] = root(j)
    members = {}
    for i in range(len(parts)):
        members.setdefault(root(i), []).append(i)

    def diagonal(group):
        low = numpy.min([parts[i].low for i in group], 0)
        high = numpy.max([parts[i].high for i in group], 0)
        return float(numpy.linalg.norm(high - low))

    candidates = [g for g in members.values() if not all(declared[i] for i in g)]
    main = max(candidates or members.values(), key=diagonal)
    floating = []
    for group in candidates:
        if group is main:
            continue
        others = [i for i in range(len(parts)) if i not in set(group)]
        pairs = sorted((box_gap(parts[i].low, parts[i].high, parts[j].low, parts[j].high), i, j)
                       for i in group for j in others)
        best = (float("inf"), None, None)
        for lower_bound, i, j in pairs:
            if lower_bound >= best[0]:
                break
            found = distance(parts[i], parts[j], best[0])
            if found < best[0]:
                best = (found, i, j)
        floating.append({
            "gap": best[0], "from": parts[best[1]].name, "to": parts[best[2]].name,
            "members": [{"name": parts[i].name,
                         "centre": ((parts[i].low + parts[i].high) / 2).tolist()}
                        for i in group if not declared[i]]})
    floating.sort(key=lambda g: -g["gap"])
    size = numpy.max([p.high for p in parts], 0) - numpy.min([p.low for p in parts], 0)
    Path(order["result"]).write_text(json.dumps({
        "parts": len(parts), "objects": sorted({p.object for p in parts}),
        "unknown": sorted(separate - names), "floating": floating, "size": size.tolist(),
        "main": {"parts": len(main), "diagonal": diagonal(main)}}), encoding="utf-8")


if __name__ == "__main__":
    if "bpy" in sys.modules:
        check(json.loads(sys.argv[sys.argv.index("--") + 1]))
    else:
        try:
            sys.exit(main(sys.argv[1:]))
        except Failure as failure:
            print("ERROR: %s" % failure, file=sys.stderr)
            sys.exit(failure.code)
