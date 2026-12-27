"""Check delivered models and pictures against the limits of their asset class.

python3 check_budget.py --budget BUDGET.json [--class NAME] FILE_OR_FOLDER...

Reads .glb, .png, .jpg, .jpeg and .webp files; a folder is searched with its subfolders.
Needs only the Python standard library.

Budget file (unknown keys are rejected, so that a typing error cannot switch a check off):
  {"note": "text, optional",
   "classes": {NAME: {"files": [PATTERN, ...], "limits": {KEY: NUMBER, ...}, "note": "..."}}}
  files   optional with --class. A pattern is compared with the end of the file path,
          for example "props/*.glb". "*" stays inside one folder name.
  limits  at least one of:
    triangles             .glb: triangles of the default scene, every node instance counted
    surfaces              .glb: drawn surfaces (mesh primitives), every node instance counted
    materials             .glb: different materials on those surfaces
    joints                .glb: joints of the largest skin
    texture_side          longest side of the largest picture, in pixels
    texture_memory_bytes  uncompressed memory with mipmaps, using the larger of the
                          WebP and fallback totals. Count each image once per path. Sum
                          width * height * 4 bytes over every level, halving (rounded down,
                          at least 1) down to 1 x 1
    file_bytes            size of the file, plus the external files a .glb refers to
                          (read only from the folder of the .glb and below)

With EXT_mesh_gpu_instancing a surface counts as one draw and its triangles once per instance.
A limit that cannot apply to a picture (triangles, ...) is not checked for it.
All nodes of the default scene count, also several distance versions kept side by side.
Triangle and surface counts do not predict frame time; surfaces only approximate draw calls.

Exit codes: 0 every file is within its limits, 2 bad input or a file that could not be
checked (this wins over 6), 6 a limit is exceeded.
"""
import argparse
import base64
import json
from pathlib import Path, PurePosixPath
import struct
import sys
from urllib.parse import unquote

OK, BAD_INPUT, OVER_BUDGET = 0, 2, 6
MODEL_LIMITS = ("triangles", "surfaces", "materials", "joints")
PICTURE_LIMITS = ("texture_side", "texture_memory_bytes", "file_bytes")
PICTURES = (".png", ".jpg", ".jpeg", ".webp")
# Asset formats this script cannot read. Skipping them in a folder would look like a pass.
UNREADABLE = (".gltf", ".fbx", ".obj", ".blend", ".dae", ".tga", ".bmp", ".dds", ".ktx", ".ktx2",
              ".basis", ".exr", ".hdr", ".psd", ".tif", ".tiff", ".gif", ".svg",
              ".usd", ".usdz", ".stl", ".ply", ".astc", ".pvr")
# Required extensions that leave the counts in the JSON readable.
KNOWN_EXTENSIONS = ("KHR_materials_", "KHR_texture_", "KHR_lights_punctual", "KHR_mesh_quantization",
                    "KHR_animation_pointer", "EXT_texture_webp", "EXT_texture_avif",
                    "EXT_mesh_gpu_instancing", "EXT_meshopt_compression", "KHR_meshopt_compression")


class Failure(Exception):
    pass


def picture_size(data):
    """Return (width, height) from a PNG, JPEG or WebP header; reject a cut off file."""
    try:
        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            size, at = None, 8
            while True:
                length, kind = struct.unpack_from(">I4s", data, at)
                if at + 12 + length > len(data):
                    raise Failure("truncated PNG")
                if at == 8:
                    if kind != b"IHDR":
                        raise Failure("PNG without header")
                    size = struct.unpack_from(">II", data, at + 8)
                if kind == b"IEND":
                    break
                at += 12 + length
        elif data.startswith(b"\xff\xd8"):
            size, at = None, 2
            while True:
                if data[at] != 0xFF:
                    raise Failure("broken JPEG")
                marker = data[at + 1]
                if marker == 0xFF:  # fill byte
                    at += 1
                    continue
                if marker == 0x01 or 0xD0 <= marker <= 0xD8:
                    at += 2
                    continue
                length = struct.unpack_from(">H", data, at + 2)[0]
                if length < 2 or at + 2 + length > len(data):
                    raise Failure("truncated JPEG")
                if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                    height, width = struct.unpack_from(">HH", data, at + 5)
                    size = width, height
                if marker == 0xDA:  # picture data follows; the end marker must come after it
                    if data.find(b"\xff\xd9", at + 2 + length) < 0:
                        raise Failure("truncated JPEG")
                    break
                at += 2 + length
        elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            if struct.unpack_from("<I", data, 4)[0] + 8 > len(data):
                raise Failure("truncated WebP")
            kind, size = data[12:16], None
            if kind == b"VP8 " and data[23:26] == b"\x9d\x01\x2a":
                size = tuple(v & 0x3FFF for v in struct.unpack_from("<HH", data, 26))
            elif kind == b"VP8L" and data[20] == 0x2F:
                bits = struct.unpack_from("<I", data, 21)[0]
                size = (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
            elif kind == b"VP8X" and len(data) >= 30:
                size = tuple(int.from_bytes(data[i:i + 3], "little") + 1 for i in (24, 27))
        else:
            raise Failure("not a PNG, JPEG or WebP picture")
    except (IndexError, struct.error):
        raise Failure("truncated picture")
    if not size or not all(size):
        raise Failure("picture size not found")
    return size


def texture_memory(width, height):
    total = 0
    while True:
        total += width * height * 4
        if width == height == 1:
            return total
        width, height = max(1, width // 2), max(1, height // 2)


def read_glb(data):
    """Split a binary glTF file into its JSON object and its binary chunk."""
    if len(data) < 20 or data[:4] != b"glTF":
        raise Failure("not a binary glTF file")
    version, length = struct.unpack_from("<II", data, 4)
    if version != 2:
        raise Failure("glTF version %d is not supported" % version)
    if length > len(data):
        raise Failure("truncated: header says %d bytes, file has %d" % (length, len(data)))
    chunks, at = [], 12
    while at < length:
        if at + 8 > length:
            raise Failure("truncated chunk header")
        size, kind = struct.unpack_from("<I4s", data, at)
        if at + 8 + size > length:
            raise Failure("truncated chunk")
        chunks.append((kind, data[at + 8:at + 8 + size]))
        at += 8 + size
    if not chunks or chunks[0][0] != b"JSON":
        raise Failure("no JSON chunk")
    try:
        document = json.loads(chunks[0][1].decode("utf-8"))
    except ValueError as error:
        raise Failure("broken JSON chunk: %s" % error)
    return document, next((body for kind, body in chunks[1:] if kind == b"BIN\0"), b"")


def item(items, index):
    """A list entry named by a glTF index. Negative numbers would silently wrap around."""
    if not isinstance(index, int) or index < 0:
        raise IndexError(index)
    return items[index]


def read_uri(path, uri):
    """Return the bytes of a data: URI or of an external file next to the model."""
    if uri.startswith("data:"):
        return base64.b64decode(uri.split(",", 1)[1], validate=True), 0
    # A model from elsewhere must not make the script read other files of this computer.
    name = unquote(uri)
    if ":" in name or "\\" in name:
        raise Failure("external file must be a relative path next to the model: %s" % uri)
    try:
        folder = path.parent.resolve()
        target = (folder / name).resolve()
        if not target.is_relative_to(folder):
            raise Failure("external file lies outside the model's folder, not read: %s" % uri)
        if not target.is_file():
            raise Failure("external file is missing or not a regular file: %s" % uri)
        data = target.read_bytes()
    except (OSError, ValueError):
        raise Failure("external file is missing or unreadable: %s" % uri)
    return data, len(data)


def model_values(path, data):
    document, binary = read_glb(data)
    try:
        values, external, notes = count_model(path, document, binary)
    except (KeyError, IndexError, TypeError, ValueError, AttributeError) as error:
        raise Failure("not valid glTF (%s: %s)" % (type(error).__name__, error))
    values["file_bytes"] = len(data) + external
    return values, notes


def count_model(path, document, binary):
    for name in document.get("extensionsRequired", []):
        if name == "KHR_draco_mesh_compression":
            continue  # reported on the primitive below
        if not name.startswith(KNOWN_EXTENSIONS):
            raise Failure("required extension %s is unknown, so the counts may be wrong" % name)

    external, buffers = 0, []
    for number, buffer in enumerate(document.get("buffers", [])):
        if "uri" in buffer:
            body, size = read_uri(path, buffer["uri"])
            external += size
        elif number == 0:
            body = binary
        elif any(name.endswith("meshopt_compression") for name in buffer.get("extensions", {})):
            buffers.append(None)  # placeholder for the decompressed data
            continue
        else:
            raise Failure("buffer %d has no data" % number)
        if len(body) < buffer["byteLength"]:
            raise Failure("truncated: buffer %d is shorter than declared" % number)
        buffers.append(body)
    views = document.get("bufferViews", [])
    for view in views:
        body = item(buffers, view["buffer"])
        if body is not None and view.get("byteOffset", 0) + view["byteLength"] > len(body):
            raise Failure("truncated: a buffer view ends outside its buffer")

    accessors = document.get("accessors", [])
    nodes = document.get("nodes", [])
    meshes = document.get("meshes", [])
    materials = document.get("materials", [])
    scenes = document.get("scenes", [])
    if not scenes:
        raise Failure("no scene, nothing to count")

    triangles = surfaces = 0
    used, seen, instanced = set(), set(), False
    todo = list(item(scenes, document.get("scene", 0)).get("nodes", []))
    while todo:
        index = todo.pop()
        node = item(nodes, index)
        if index in seen:
            raise Failure("node %d appears twice in the scene tree" % index)
        seen.add(index)
        todo.extend(node.get("children", []))
        if "mesh" not in node:
            continue
        copies = 1
        instancing = node.get("extensions", {}).get("EXT_mesh_gpu_instancing")
        if instancing is not None:
            counts = {item(accessors, a)["count"] for a in instancing["attributes"].values()}
            if len(counts) != 1:
                raise Failure("instancing attributes are missing or differ in length")
            copies, instanced = counts.pop(), True
        for primitive in item(meshes, node["mesh"])["primitives"]:
            if "KHR_draco_mesh_compression" in primitive.get("extensions", {}):
                raise Failure("Draco compressed mesh cannot be counted reliably; "
                              "check an export without Draco")
            mode = primitive.get("mode", 4)
            if mode not in (4, 5, 6):
                raise Failure("primitive mode %s is not supported (only triangles, strips, fans)" % mode)
            position = item(accessors, primitive["attributes"]["POSITION"])
            count = item(accessors, primitive["indices"])["count"] if "indices" in primitive \
                else position["count"]
            if not isinstance(count, int) or count < 0 or (mode == 4 and count % 3):
                raise Failure("primitive has an impossible number of corners: %s" % count)
            triangles += copies * (count // 3 if mode == 4 else max(count - 2, 0))
            surfaces += 1
            material = primitive.get("material")
            if material is not None:
                item(materials, material)
            used.add(material)

    images = document.get("images", [])
    sizes = []
    for number, image in enumerate(images):
        if "uri" in image:
            body, size = read_uri(path, image["uri"])
            external += size
        else:
            view = item(views, image["bufferView"])
            start = view.get("byteOffset", 0)
            body = item(buffers, view["buffer"])[start:start + view["byteLength"]]
        try:
            sizes.append(picture_size(body))
        except Failure as error:
            raise Failure("image %d: %s" % (number, error))

    values = {"triangles": triangles, "surfaces": surfaces, "materials": len(used),
              "joints": max((len(s["joints"]) for s in document.get("skins", [])), default=0),
              **picture_values(sizes, document.get("textures", []))}
    notes = []
    if instanced:
        notes.append("EXT_mesh_gpu_instancing: one draw per surface, triangles of all instances counted")
    if len(scenes) > 1:
        notes.append("%d scenes, only the default scene counted" % len(scenes))
    return values, external, notes


def picture_values(sizes, textures=()):
    # Compare complete loads so a shared image counts once even across textures.
    webp, fallback = set(), set()
    for texture in textures:
        extension = texture.get("extensions", {}).get("EXT_texture_webp")
        base = texture.get("source")
        if extension is None and base is None:
            continue
        preferred = extension["source"] if extension is not None else base
        webp.add(preferred)
        fallback.add(base if base is not None else preferred)

    # Keep counting pictures outside the texture list on both paths.
    extra = set(range(len(sizes))) - webp - fallback
    memory = [texture_memory(*size) for size in sizes]
    return {
        "texture_side": max((max(size) for size in sizes), default=0),
        "texture_memory_bytes": max(
            sum(item(memory, index) for index in path | extra)
            for path in (webp, fallback)
        ),
    }


def read_budget(path):
    def only(entry, allowed, where):
        if not isinstance(entry, dict):
            raise Failure("%s must be a JSON object" % where)
        unknown = sorted(set(entry) - set(allowed))
        if unknown:
            raise Failure("%s: unknown key %s" % (where, ", ".join(unknown)))

    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Failure("cannot read budget file %s: %s" % (path, error))
    only(data, ("classes", "note"), "budget file")
    classes = data.get("classes")
    if not isinstance(classes, dict) or not classes:
        raise Failure("budget file needs a non-empty object 'classes'")
    for name, entry in classes.items():
        only(entry, ("files", "limits", "note"), "class %s" % name)
        limits = entry.get("limits")
        only(limits, MODEL_LIMITS + PICTURE_LIMITS, "limits of class %s" % name)
        if not limits:
            raise Failure("class %s has no limit" % name)
        for key, value in limits.items():
            if type(value) is not int or value < 0:
                raise Failure("class %s: limit %s must be a whole number of 0 or more" % (name, key))
        files = entry.get("files", [])
        if not isinstance(files, list) or not all(isinstance(f, str) and f for f in files):
            raise Failure("class %s: files must be a list of patterns" % name)
    return classes


def find_files(paths, problems):
    found = {}
    for name in paths:
        path = Path(name)
        if path.is_dir():
            inside = [p for p in sorted(path.rglob("*"))
                      if p.is_file() and p.suffix.lower() in (".glb",) + PICTURES + UNREADABLE]
            # Not followed, because links can form loops; silence would look like a pass.
            problems += ["%s: linked folder is not searched, name it as a path of its own" % p
                         for p in sorted(path.rglob("*")) if p.is_symlink() and p.is_dir()]
            if not inside:
                problems.append("%s: no model or picture file found" % name)
        elif path.is_file():
            inside = [path]
        else:
            inside = []
            problems.append("%s: no such file or folder" % name)
        for file in inside:
            found.setdefault(file.resolve(), file)
    return list(found.values())


def class_of(file, classes, forced):
    if forced:
        return forced
    full = PurePosixPath(file.resolve().as_posix())
    matches = [name for name, entry in classes.items()
               if any(full.match(pattern) for pattern in entry.get("files", []))]
    if len(matches) != 1:
        raise Failure("matches several classes: %s" % ", ".join(matches) if matches else
                      "unknown class: no pattern matches; add one or use --class")
    return matches[0]


def check_file(file):
    suffix = file.suffix.lower()
    if suffix != ".glb" and suffix not in PICTURES:
        raise Failure("this format cannot be checked (only .glb, PNG, JPEG, WebP)")
    try:
        data = file.read_bytes()
    except OSError as error:
        raise Failure("unreadable: %s" % error.strerror)
    if suffix == ".glb":
        return model_values(file, data)
    return {**picture_values([picture_size(data)]), "file_bytes": len(data)}, []


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+", help="files or folders")
    parser.add_argument("--budget", required=True, help="budget file (JSON)")
    parser.add_argument("--class", dest="forced", help="class of all given files")
    args = parser.parse_args(argv)
    try:
        classes = read_budget(args.budget)
        if args.forced and args.forced not in classes:
            raise Failure("unknown class: %s (known: %s)" % (args.forced, ", ".join(classes)))
    except Failure as error:
        print("error: %s" % error, file=sys.stderr)
        return BAD_INPUT

    problems, over = [], []
    for file in find_files(args.paths, problems):
        try:
            name = class_of(file, classes, args.forced)
            values, notes = check_file(file)
            limits = classes[name]["limits"]
            checked = {k: v for k, v in limits.items() if k in values}
            if not checked:
                raise Failure("class %s has no limit that applies to this file" % name)
        except Failure as error:
            problems.append("%s: %s" % (file, error))
            continue
        print("%s [%s]: %s" % (file, name, ", ".join("%s=%d" % v for v in values.items())))
        for note in notes:
            print("  note: %s" % note)
        over += ["%s: %s %d is over the limit %d of class %s" % (file, key, values[key], limit, name)
                 for key, limit in checked.items() if values[key] > limit]
    for line in over:
        print("OVER %s" % line)
    for line in problems:
        print("NOT CHECKED %s" % line, file=sys.stderr)
    return BAD_INPUT if problems else OVER_BUDGET if over else OK


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
