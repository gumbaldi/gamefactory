"""Look for holes and for things that pass through each other, from places a player can reach.

python3 check_scene.py MODEL.glb|MODEL.blend --eye=X,Y,Z [--eye=...] [--ignore NAME] [--two-sided NAME]
                       [--soft NAME] [--rays 6000] [--blender PATH]

From every eye it looks in all directions. Whoever sees a surface from behind looks through a hole:
a missing wall, an open roof, a gap between two parts. Engines hide surfaces seen from behind, so
the sky shows there. Positions are metres in Blender axes, Z up.

--ignore     object the looks pass, such as leaves or water
--two-sided  object that may be seen from behind, such as cloth or a pane
--soft       object that must not pass through the others, such as a plant beside a closed window;
             an edge that reaches less than 2 mm through counts as touching; --ignore the ground
             that plants grow out of

NAME is an object or a material and may be given several times. Every other surface counts as
one-sided, also when its material says otherwise.

Exit codes: 0 passed, 2 bad input, 3 Blender not found, 4 Blender failed, 6 findings.
"""
import argparse
import json
import math
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))  # Blender does not add it
from render_views import (BAD_INPUT, OK, Failure, blender_failure, check_model, evaluated_meshes,
                          find_blender, load_model, read_json, run_blender)

FINDINGS = 6
TOUCH = .002  # metres
LISTED = 15


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("model")
    parser.add_argument("--eye", action="append", default=[], metavar="X,Y,Z")
    parser.add_argument("--ignore", action="append", default=[], metavar="NAME")
    parser.add_argument("--two-sided", action="append", default=[], metavar="NAME")
    parser.add_argument("--soft", action="append", default=[], metavar="NAME")
    parser.add_argument("--rays", type=int, default=6000, help="looks per eye")
    parser.add_argument("--blender", help="executable (default: blender-5.2, then blender)")
    args = parser.parse_args(argv)

    model = check_model(args.model)
    eyes = []
    for text in args.eye:
        try:
            eye = [float(x) for x in text.split(",")]
        except ValueError:
            eye = []
        if len(eye) != 3 or not all(map(math.isfinite, eye)):
            raise Failure(BAD_INPUT, "--eye needs three numbers such as --eye=0,-4,1.6, got %r" % text)
        eyes.append(eye)
    if not eyes and not args.soft:
        raise Failure(BAD_INPUT, "give at least one --eye or --soft")
    if args.rays < 1:
        raise Failure(BAD_INPUT, "--rays must be above 0")

    with tempfile.TemporaryDirectory() as folder:
        result = Path(folder) / "scene.json"
        run = run_blender(find_blender(args.blender), __file__, {
            "model": str(model), "result": str(result), "eyes": eyes, "rays": args.rays,
            "ignore": args.ignore, "two_sided": args.two_sided, "soft": args.soft})
        if run.returncode or not result.is_file():
            raise blender_failure(run)
        report = read_json(result)

    if report["unknown"]:
        raise Failure(BAD_INPUT, "no such object or material: %s\nin the model: %s"
                      % (", ".join(report["unknown"]), ", ".join(report["names"])))
    if eyes:
        print("HOLES: %d of %d looks end on the back of a surface"
              % (sum(f["count"] for f in report["holes"]), len(eyes) * args.rays))
        for found in report["holes"][:LISTED]:
            print("    %d x %s near (%.2f, %.2f, %.2f), seen from (%.2f, %.2f, %.2f)"
                  % (found["count"], found["name"], *found["at"], *found["eye"]))
    if args.soft:
        print("PASSING THROUGH: %d edges" % sum(f["count"] for f in report["through"]))
        for found in report["through"][:LISTED]:
            print("    %d x %s through %s, for example at (%.2f, %.2f, %.2f)"
                  % (found["count"], found["name"], found["solid"], *found["at"]))
    failed = report["holes"] or report["through"]
    print("FAILED" if failed else "PASSED")
    return FINDINGS if failed else OK


# Inside Blender

def build(meshes):
    """One search tree for many meshes, and the name of every face."""
    from mathutils.bvhtree import BVHTree
    points, faces, names = [], [], []
    for name, vertices, polygons in meshes:
        start = len(points)
        points += vertices
        faces += [[start + i for i in polygon] for polygon in polygons]
        names += [name] * len(polygons)
    return (BVHTree.FromPolygons(points, faces) if faces else None), names


def directions(count):
    """Evenly spread over the sphere."""
    from mathutils import Vector
    for k in range(count):
        z = 1 - (2 * k + 1) / count
        turn, flat = math.pi * (1 + 5 ** .5) * (k + .5), math.sqrt(1 - z * z)
        yield Vector((math.cos(turn) * flat, math.sin(turn) * flat, z))


def find_holes(meshes, eyes, rays, two_sided):
    from mathutils import Vector
    tree, names = build(meshes)
    found = {}
    for eye in eyes if tree else []:
        for look in directions(rays):
            hit, normal, face, _ = tree.ray_cast(Vector(eye), look)
            if hit is None or names[face] in two_sided or normal.dot(look) < 1e-4:
                continue
            # A sheet modelled with two faces has a front at the same place.
            if any(other.dot(look) < -1e-4 for _, other, _, _ in tree.find_nearest_range(hit, .0015)):
                continue
            entry = found.setdefault((names[face], *(round(c) for c in hit)),
                                     {"name": names[face], "count": 0, "at": list(hit), "eye": eye})
            entry["count"] += 1
    return sorted(found.values(), key=lambda f: -f["count"])


def find_through(soft, solid):
    tree, names = build(solid)
    found = {}
    for name, points, polygons in soft if tree else []:
        edges = {(min(a, b), max(a, b)) for p in polygons for a, b in zip(p, p[1:] + p[:1])}
        for a, b in edges:
            start, way = points[a], points[b] - points[a]
            length = way.length
            if length <= 2 * TOUCH:
                continue
            hit, _, face, _ = tree.ray_cast(start + way * (TOUCH / length), way, length - 2 * TOUCH)
            if hit is not None:
                entry = found.setdefault((name, names[face]), {
                    "name": name, "solid": names[face], "count": 0, "at": list(hit)})
                entry["count"] += 1
    return sorted(found.values(), key=lambda f: -f["count"])


def load_meshes(bpy):
    """(object, material, points, polygons) for every object and every material on it."""
    for name, mesh, matrix in evaluated_meshes(bpy):
        points = [matrix @ v.co for v in mesh.vertices]
        groups = {}
        for polygon in mesh.polygons:
            slots = mesh.materials
            material = slots[polygon.material_index] if polygon.material_index < len(slots) else None
            groups.setdefault(material.name if material else "", []).append(list(polygon.vertices))
        for material, polygons in groups.items():
            yield name, material, points, polygons


def check(order):
    import bpy
    load_model(bpy, order["model"])
    meshes = list(load_meshes(bpy))
    if not meshes:
        raise RuntimeError("the model has no mesh faces")
    known = {name for mesh in meshes for name in mesh[:2] if name}
    ignore, two_sided, soft = (set(order[k]) for k in ("ignore", "two_sided", "soft"))
    unknown = (ignore | two_sided | soft) - known
    report = {"names": sorted(known), "unknown": sorted(unknown), "holes": [], "through": []}

    def chosen(names, wanted):
        return [("%s / %s" % (m[0], m[1]) if m[1] else m[0], m[2], m[3])
                for m in meshes if bool(names & {m[0], m[1]}) == wanted]

    if not unknown:
        both = {name for name, _, _ in chosen(two_sided, True)}
        report["holes"] = find_holes(chosen(ignore, False), order["eyes"], order["rays"], both)
        report["through"] = find_through(chosen(soft, True), chosen(soft | ignore, False))
    Path(order["result"]).write_text(json.dumps(report), encoding="utf-8")


if __name__ == "__main__":
    if "bpy" in sys.modules:
        check(json.loads(sys.argv[sys.argv.index("--") + 1]))
    else:
        try:
            sys.exit(main(sys.argv[1:]))
        except Failure as failure:
            print("ERROR: %s" % failure, file=sys.stderr)
            sys.exit(failure.code)
