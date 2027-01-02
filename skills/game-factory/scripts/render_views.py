# Parts adapted from skills/blender-image-to-3d/scripts/review_render.py (Workbench and camera setup)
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

"""Render a model in fixed orthographic views for comparison with a model sheet.

python3 render_views.py MODEL.glb|MODEL.blend --out DIR [--job JOB.json] [--forward +X]
                        [--views front,back,left,right,top] [--res 1024] [--blender PATH]

Writes DIR/<view>.png (transparent background) and DIR/render_info.json (model size in metres
and viewing direction of each view). Up is Blender's +Z. "forward" is the Blender axis the
object's front points to. A .glb is converted on import: glTF +Z becomes Blender -Y.

The script starts Blender and runs this same file inside it.

Job file (shared with compare_views.py; paths are relative to it; unknown keys are ignored):
  name            label of the object
  dimensions_m    {"length": .., "width": .., "height": ..} real size from the fact sheet, metres
  forward         "+X", "-X", "+Y" or "-Y"
  sheet           path of the drawn model sheet
  views           {view name: {box, direction, ground_row, mask, front_points, tolerance}}
    box           [left, top, right, bottom] in sheet pixels, inside the frame lines
    direction     side of the object the view shows: front, back, left, right or top
    ground_row    optional: sheet row; this row and everything below it is background
    mask          optional: hand-made mask (white = object), size of the sheet or of the box
    front_points  optional, left/right/top views: where the front points in the drawing.
                  Default: left (left and top view), right (right view).
    tolerance     optional: colour distance from the background that counts as object (40)
  separate_parts  optional, used by check_parts.py: names of parts that do not touch the rest
                  on purpose. A name is an object name (all its pieces) or one piece as
                  check_parts.py prints it, for example "Body#3".

Exit codes: 0 done, 2 bad input, 3 Blender not found, 4 Blender failed.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

VIEWS = ("front", "back", "left", "right", "top")
FORWARD = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0)}
OK, BAD_INPUT, MISSING_DEPENDENCY, BLENDER_FAILED, UNRELIABLE = 0, 2, 3, 4, 5


class Failure(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def read_json(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Failure(BAD_INPUT, "cannot read %s: %s" % (path, error))
    if not isinstance(data, dict):
        raise Failure(BAD_INPUT, "%s must contain a JSON object" % path)
    return data


def camera_axes(forward, view):
    """Return (towards the viewer, image right, image up) as model-space vectors."""
    f, up = FORWARD[forward], (0, 0, 1)

    def cross(a, b):
        return tuple(a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3]
                     for i in range(3))

    def neg(a):
        return tuple(-v for v in a)

    left = cross(up, f)
    towards = {"front": f, "back": neg(f), "left": left, "right": neg(left), "top": up}[view]
    image_up = neg(left) if view == "top" else up
    return towards, cross(image_up, towards), image_up


def axis_name(vector):
    index = next(i for i, v in enumerate(vector) if v)
    return ("+" if vector[index] > 0 else "-") + "XYZ"[index]


def default_blender():
    """Prefer the LTS executable when several versions share PATH."""
    return shutil.which("blender-5.2") or shutil.which("blender")


def find_blender(name):
    blender = default_blender() if name is None else shutil.which(name)
    if not blender:
        raise Failure(MISSING_DEPENDENCY, "Blender not found: %s (use --blender)" %
                      (name or "blender-5.2 or blender"))
    return blender


def background_env():
    """Avoid waiting for an audio server during silent renders in restricted environments."""
    return {"ALSOFT_DRIVERS": "null", **os.environ}


def run_blender(blender, script, order):
    """Run a script of this folder inside Blender; order reaches it as JSON."""
    from scratch import job_environment, temporary_directory
    with temporary_directory("blender") as folder:
        env = job_environment(folder, os.environ.get("GAMEFACTORY_WORK", folder))
        env.setdefault("ALSOFT_DRIVERS", "null")
        return subprocess.run([blender, "--background", "--factory-startup", "--disable-autoexec",
                               "--python-exit-code", "1", "--python", str(Path(script).resolve()),
                               "--", json.dumps(order)], capture_output=True, text=True,
                              errors="replace", env=env)


def blender_failure(run):
    tail = "\n".join((run.stdout + run.stderr).strip().splitlines()[-15:])
    return Failure(BLENDER_FAILED, "Blender failed (exit %d):\n%s" % (run.returncode, tail))


def check_model(path):
    model = Path(path).resolve()
    if not model.is_file():
        raise Failure(BAD_INPUT, "model file not found: %s" % model)
    if model.suffix.lower() not in (".glb", ".blend"):
        raise Failure(BAD_INPUT, "model must be a .glb or .blend file: %s" % model)
    return model


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("model")
    parser.add_argument("--out", required=True)
    parser.add_argument("--job", help="job file; supplies forward")
    parser.add_argument("--forward", help="+X, -X, +Y or -Y; overrides the job file "
                                          "(write --forward=-Y for negative axes)")
    parser.add_argument("--views", default=",".join(VIEWS))
    parser.add_argument("--res", type=int, default=1024, help="width and height of each picture")
    parser.add_argument("--blender", help="executable (default: blender-5.2, then blender)")
    args = parser.parse_args(argv)

    model = check_model(args.model)
    forward = args.forward or (read_json(args.job).get("forward") if args.job else None)
    if forward not in FORWARD:
        raise Failure(BAD_INPUT, "forward axis must be +X, -X, +Y or -Y "
                                 "(--forward or \"forward\" in the job file), got %r" % forward)
    views = [v for v in args.views.split(",") if v]
    if not views or set(views) - set(VIEWS):
        raise Failure(BAD_INPUT, "views must be chosen from " + ", ".join(VIEWS))
    if args.res < 64:
        raise Failure(BAD_INPUT, "--res must be at least 64")
    blender = find_blender(args.blender)

    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    # Remove older results, so that a failed run cannot be measured as if it were new.
    results = [out / "render_info.json"] + [out / (v + ".png") for v in VIEWS]
    for path in results:
        path.unlink(missing_ok=True)
    order = {"model": str(model), "out": str(out), "forward": forward,
             "views": views, "res": args.res}
    run = run_blender(blender, __file__, order)
    wanted = [results[0]] + [out / (v + ".png") for v in views]
    if run.returncode or not all(p.is_file() for p in wanted):
        for path in results:
            path.unlink(missing_ok=True)
        raise blender_failure(run)
    info = read_json(results[0])
    print("model size in metres: " + "  ".join("%s %.3f" % i for i in info["size_m"].items()))
    for name, view in info["views"].items():
        print("%-5s camera on %s, image right %s, image up %s: %s" % (
            name, view["towards_viewer"], view["image_right"], view["image_up"],
            out / (name + ".png")))
    return OK


# Inside Blender

def load_model(bpy, model):
    if model.lower().endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=model, load_ui=False, use_scripts=False)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=model)
    # Make the viewport show what the render shows, so that the measured size matches.
    for collection in bpy.data.collections:
        collection.hide_viewport = collection.hide_render
        if collection.name == "glTF_not_exported":  # bone shapes added by the importer
            collection.hide_viewport = collection.hide_render = True
    for obj in bpy.context.view_layer.objects:
        obj.hide_viewport = obj.hide_render
        obj.hide_set(obj.hide_render)
    bpy.context.view_layer.update()


def evaluated_meshes(bpy):
    """Yield (object name, mesh, world matrix) for everything that is rendered."""
    for instance in bpy.context.evaluated_depsgraph_get().object_instances:
        obj = instance.object
        if obj.type not in ("MESH", "CURVE", "SURFACE", "META", "FONT") or obj.original.hide_render:
            continue
        mesh = obj.to_mesh()
        if mesh is None:
            continue
        yield obj.original.name, mesh, instance.matrix_world.copy()
        obj.to_mesh_clear()


def bounds(bpy):
    """Tight world bounds of all rendered geometry, from the evaluated vertices."""
    low, high = [float("inf")] * 3, [float("-inf")] * 3
    for _, mesh, matrix in evaluated_meshes(bpy):
        for vertex in mesh.vertices:
            point = matrix @ vertex.co
            for i in range(3):
                low[i] = min(low[i], point[i])
                high[i] = max(high[i], point[i])
    if low[0] > high[0]:
        raise RuntimeError("the model has no visible geometry")
    return low, high


def render(order):
    import bpy
    from mathutils import Matrix, Vector

    load_model(bpy, order["model"])
    low, high = bounds(bpy)
    size = [high[i] - low[i] for i in range(3)]
    center = Vector([(low[i] + high[i]) / 2 for i in range(3)])
    extent = max(size)
    if extent <= 0:
        raise RuntimeError("the model has no size")

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.film_transparent = True
    scene.render.use_compositing = scene.render.use_sequencer = False
    scene.render.use_border = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_x = scene.render.resolution_y = order["res"]
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.view_settings.view_transform = "Standard"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"

    camera = bpy.data.objects.new("_compare_camera", bpy.data.cameras.new("_compare_camera"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = extent * 1.1
    camera.data.clip_start = extent * 0.01
    camera.data.clip_end = extent * 10

    forward_index = next(i for i, v in enumerate(FORWARD[order["forward"]]) if v)
    info = {"model": order["model"], "forward": order["forward"],
            "size_m": {"length": size[forward_index], "width": size[1 - forward_index],
                       "height": size[2]},
            "m_per_px": camera.data.ortho_scale / order["res"], "views": {}}
    for view in order["views"]:
        towards, right, up = camera_axes(order["forward"], view)
        rotation = Matrix((right, up, towards)).transposed().to_4x4()
        camera.matrix_world = Matrix.Translation(center + Vector(towards) * extent * 3) @ rotation
        scene.render.filepath = str(Path(order["out"]) / (view + ".png"))
        bpy.ops.render.render(write_still=True)
        info["views"][view] = {"towards_viewer": axis_name(towards),
                               "image_right": axis_name(right), "image_up": axis_name(up)}
    Path(order["out"], "render_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")


if __name__ == "__main__":
    if "bpy" in sys.modules:
        render(json.loads(sys.argv[sys.argv.index("--") + 1]))
    else:
        try:
            sys.exit(main(sys.argv[1:]))
        except Failure as failure:
            print("ERROR: %s" % failure, file=sys.stderr)
            sys.exit(failure.code)
