"""Look for holes, for things that pass through each other and for moving parts that hit something.

python3 check_scene.py MODEL.glb|MODEL.blend --eye=X,Y,Z [--eye=...] [--ignore NAME] [--two-sided NAME]
                       [--soft NAME] [--turn=NAME@X,Y,Z@AXIS@DEGREES] [--slide=NAME@DX,DY,DZ]
                       [--rays 6000] [--blender PATH]

From every eye it looks in all directions. Whoever sees a surface from behind looks through a hole:
a missing wall, an open roof, a gap between two parts. Engines hide surfaces seen from behind, so
the sky shows there. Positions are metres in Blender axes, Z up.

--ignore     object the looks pass, such as leaves or water
--two-sided  object that may be seen from behind, such as cloth or a pane
--soft       object that must not pass through the others, such as a plant beside a closed window;
             an edge that reaches less than 2 mm through counts as touching; --ignore the ground
             that plants grow out of
--turn       object that swings, such as a door or a shutter: a point on its hinge line, the axis
             x, y or z and the angle, counterclockwise when the axis points at you
--slide      object that slides, such as a drawer: the whole way in metres

A moving part is taken along its way while everything else stays still. Pieces it already touches at
the start, such as its hinge, cannot be judged. They are listed and do not fail the check: look
whether each belongs there.

NAME is an object or a material and may be given several times. Every other surface counts as
one-sided, also when its material says otherwise.

Exit codes: 0 passed, 2 bad input, 3 Blender not found, 4 Blender failed, 6 findings.
"""
import argparse
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))  # Blender does not add it
from scratch import temporary_directory
from render_views import (BAD_INPUT, OK, Failure, blender_failure, check_model, evaluated_meshes,
                          find_blender, load_model, read_json, run_blender)

FINDINGS = 6
TOUCH = .002  # metres
LISTED = 15
STEP = .01  # metres the farthest point of a moving part travels between two looks


def numbers(text, count):
    try:
        values = [float(x) for x in text.split(",")]
    except ValueError:
        return None
    return values if len(values) == count and all(map(math.isfinite, values)) else None


def read_move(text, turn):
    """One --turn or --slide as the dictionary Blender gets."""
    fields = text.rsplit("@", 3 if turn else 1)
    if turn and len(fields) == 4:
        point, angle = numbers(fields[1], 3), numbers(fields[3], 1)
        if fields[0] and point and angle and angle[0] and fields[2].lower() in ("x", "y", "z"):
            return {"name": fields[0], "point": point, "axis": fields[2].upper(), "degrees": angle[0]}
    if not turn and len(fields) == 2:
        way = numbers(fields[1], 3)
        if fields[0] and way and any(way):
            return {"name": fields[0], "way": way}
    raise Failure(BAD_INPUT, ("--turn needs NAME@X,Y,Z@AXIS@DEGREES such as --turn=door@1,0,0@z@90, got %r"
                              if turn else "--slide needs NAME@DX,DY,DZ such as --slide=drawer@0,-.4,0, got %r")
                  % text)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("model")
    parser.add_argument("--eye", action="append", default=[], metavar="X,Y,Z")
    parser.add_argument("--ignore", action="append", default=[], metavar="NAME")
    parser.add_argument("--two-sided", action="append", default=[], metavar="NAME")
    parser.add_argument("--soft", action="append", default=[], metavar="NAME")
    parser.add_argument("--turn", action="append", default=[], metavar="NAME@X,Y,Z@AXIS@DEGREES")
    parser.add_argument("--slide", action="append", default=[], metavar="NAME@DX,DY,DZ")
    parser.add_argument("--rays", type=int, default=6000, help="looks per eye")
    parser.add_argument("--blender", help="executable (default: blender-5.2, then blender)")
    args = parser.parse_args(argv)

    model = check_model(args.model)
    eyes = []
    for text in args.eye:
        eye = numbers(text, 3)
        if not eye:
            raise Failure(BAD_INPUT, "--eye needs three numbers such as --eye=0,-4,1.6, got %r" % text)
        eyes.append(eye)
    moves = [read_move(text, True) for text in args.turn] + [read_move(text, False) for text in args.slide]
    if not eyes and not args.soft and not moves:
        raise Failure(BAD_INPUT, "give at least one --eye, --soft, --turn or --slide")
    if args.rays < 1:
        raise Failure(BAD_INPUT, "--rays must be above 0")

    with temporary_directory("check-scene") as folder:
        result = Path(folder) / "scene.json"
        run = run_blender(find_blender(args.blender), __file__, {
            "model": str(model), "result": str(result), "eyes": eyes, "rays": args.rays,
            "ignore": args.ignore, "two_sided": args.two_sided, "soft": args.soft,
            "moves": moves})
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
    for found in report["blocked"]:
        move = moves[found["move"]]
        way = "%.0f degrees" % abs(move["degrees"]) if "axis" in move else "%.2f m" % math.hypot(*move["way"])
        print("MOVING %s over %s: %s" % (move["name"], way, "hits" if found["hits"] else "nothing new in the way"))
        for hit in found["hits"][:LISTED]:
            print("    %s after %.0f%% of the way, near (%.2f, %.2f, %.2f)"
                  % (hit["name"], hit["part"] * 100, *hit["at"]))
        for touch in found["touching"][:LISTED]:
            print("    touches from the start, is that meant? %s near (%.2f, %.2f, %.2f)%s"
                  % (touch["name"], *touch["at"], ", %.2f m from the hinge line" % touch["off"]
                     if "axis" in move else ""))
    failed = report["holes"] or report["through"] or any(f["hits"] for f in report["blocked"])
    unsure = any(f["touching"] for f in report["blocked"])
    print("FAILED" if failed else "PASSED, except for what touches from the start" if unsure else "PASSED")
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


def centre_of(points, face):
    from mathutils import Vector
    return sum((points[i] for i in face), Vector()) / len(face)


def pieces(solid, names, pairs, place, off):
    """Every face of the connected pieces that are touched, and one entry for each piece."""
    wanted = {names[other] for _, other in pairs}
    corners, at, face = {}, {}, 0
    for name, points, polygons in solid:
        for polygon in polygons if name in wanted else []:
            # Exports double the points along sharp edges, so places count, not numbers.
            keys = [(name, *(round(c, 4) for c in points[i])) for i in polygon]
            corners[face] = keys
            for key in keys:
                at.setdefault(key, []).append(face)
            face += 1
        if name not in wanted:
            face += len(polygons)
    piece, found = {}, []
    for own, other in pairs:
        where = place(own)
        if other not in piece:
            found.append({"name": names[other], "at": list(where), "off": off(where)})
            piece[other], todo = found[-1], [other]
            while todo:
                for key in corners[todo.pop()]:
                    for near in at.pop(key, []):
                        if near not in piece:
                            piece[near] = found[-1]
                            todo.append(near)
        elif off(where) > piece[other]["off"]:
            piece[other].update(at=list(where), off=off(where))
    return set(piece), sorted(found, key=lambda f: -f["off"])


def find_blocked(move, part, solid):
    """What a part meets on its way, each thing once and at the first place."""
    from mathutils import Matrix, Vector
    tree, names = build(solid)
    points = [p for _, vertices, _ in part for p in vertices]
    faces, start = [], 0
    for _, vertices, polygons in part:
        faces += [[start + i for i in polygon] for polygon in polygons]
        start += len(vertices)
    if "axis" in move:
        centre, axis = Vector(move["point"]), "XYZ".index(move["axis"])
        def off(point):
            return math.hypot(*(c for i, c in enumerate(point - centre) if i != axis))

        length = max(map(off, points)) * math.radians(abs(move["degrees"]))

        def place(share):
            turn = Matrix.Rotation(math.radians(move["degrees"] * share), 4, move["axis"])
            return Matrix.Translation(centre) @ turn @ Matrix.Translation(-centre)
    else:
        way = Vector(move["way"])
        length = way.length

        def off(point):
            return 0

        def place(share):
            return Matrix.Translation(way * share)

    from mathutils.bvhtree import BVHTree
    steps, hits = max(1, math.ceil(length / STEP)), {}
    for k in range(steps + 1 if tree else 0):
        matrix = place(k / steps)
        moved = [matrix @ p for p in points]
        pairs = BVHTree.FromPolygons(moved, faces).overlap(tree)
        if k == 0:
            touching, touches = pieces(solid, names, pairs, lambda own: centre_of(moved, faces[own]), off)
            continue
        for own, other in pairs:
            name = names[other]
            if other not in touching and name not in hits:
                hits[name] = {"name": name, "part": k / steps, "at": list(centre_of(moved, faces[own]))}
    return {"hits": list(hits.values()), "touching": touches if tree else []}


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
    unknown = (ignore | two_sided | soft | {move["name"] for move in order["moves"]}) - known
    report = {"names": sorted(known), "unknown": sorted(unknown), "holes": [], "through": [],
              "blocked": []}

    def chosen(names, wanted):
        return [("%s / %s" % (m[0], m[1]) if m[1] else m[0], m[2], m[3])
                for m in meshes if bool(names & {m[0], m[1]}) == wanted]

    if not unknown:
        both = {name for name, _, _ in chosen(two_sided, True)}
        report["holes"] = find_holes(chosen(ignore, False), order["eyes"], order["rays"], both)
        report["through"] = find_through(chosen(soft, True), chosen(soft | ignore, False))
        for number, move in enumerate(order["moves"]):
            part = {move["name"]}
            report["blocked"].append({"move": number, **find_blocked(
                move, chosen(part, True), chosen(part | ignore, False))})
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
