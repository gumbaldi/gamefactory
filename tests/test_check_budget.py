"""Check check_budget.py with tiny models and pictures built here, without any engine."""
import base64
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/check_budget.py"


def png(width, height):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(b"\0" * (width * 4 + 1) * height)) + chunk(b"IEND", b""))


def jpeg(width, height):
    app = b"\xff\xe0" + struct.pack(">H", 4) + b"ab"
    frame = b"\xff\xc0" + struct.pack(">HBHHB", 11, 8, height, width, 1) + b"\x01\x11\x00"
    scan = b"\xff\xda" + struct.pack(">H", 8) + b"\x01\x01\x00\x00\x3f\x00" + b"\x12\x34"
    return b"\xff\xd8" + app + frame + scan + b"\xff\xd9"


def webp(kind, body):
    return b"RIFF" + struct.pack("<I", 12 + len(body)) + b"WEBP" + kind + struct.pack("<I", len(body)) + body


def webps(width, height):
    bits = (width - 1) | (height - 1) << 14
    return {"lossy": webp(b"VP8 ", b"\0\0\0\x9d\x01\x2a" + struct.pack("<HH", width, height)),
            "lossless": webp(b"VP8L", b"\x2f" + struct.pack("<I", bits)),
            "extended": webp(b"VP8X", b"\0\0\0\0" + (width - 1).to_bytes(3, "little")
                             + (height - 1).to_bytes(3, "little"))}


def glb(document, binary=b""):
    text = json.dumps(document).encode()
    text += b" " * (-len(text) % 4)
    binary += b"\0" * (-len(binary) % 4)
    body = struct.pack("<I4s", len(text), b"JSON") + text
    if binary:
        body += struct.pack("<I4s", len(binary), b"BIN\0") + binary
    return struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body


def model(corners=6, **changes):
    """One node with one indexed triangle primitive; accessor 1 holds the indices."""
    document = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
                "nodes": [{"mesh": 0}], "materials": [{}],
                "accessors": [{"count": 4}, {"count": corners}],
                "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1,
                                            "material": 0}]}]}
    document.update(changes)
    return document


def mesh(**primitive):
    return [{"primitives": [dict({"attributes": {"POSITION": 0}}, **primitive)]}]


class BudgetTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def file(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def run_check(self, code, *paths, limits=None, budget=None, forced=True):
        if budget is None:
            budget = {"classes": {"prop": {"limits": limits or {"triangles": 1000, "file_bytes": 10**7}}}}
        self.file("budget.json", json.dumps(budget).encode())
        command = [sys.executable, str(SCRIPT), "--budget", str(self.root / "budget.json")]
        command += ["--class", "prop"] if forced else []
        result = subprocess.run(command + [str(p) for p in paths], capture_output=True, text=True)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        self.assertNotIn("Traceback", output)
        return output

    def check_model(self, code, document, binary=b"", **options):
        return self.run_check(code, self.file("m.glb", glb(document, binary)), **options)

    def test_counts_per_node_instance(self):
        document = model(corners=9, scenes=[{"nodes": [0, 2]}],
                         nodes=[{"mesh": 0, "children": [1]}, {"mesh": 0}, {"name": "empty"}])
        output = self.check_model(0, document)
        self.assertIn("triangles=6, surfaces=2, materials=1", output)

    def test_within_and_over_every_limit(self):
        picture = png(8, 2)
        document = model(buffers=[{"byteLength": len(picture)}],
                         bufferViews=[{"buffer": 0, "byteLength": len(picture)}],
                         images=[{"bufferView": 0, "mimeType": "image/png"}],
                         textures=[{"source": 0}],
                         skins=[{"joints": [0]}, {"joints": [0, 0, 0]}])
        memory = (8 * 2 + 4 * 1 + 2 * 1 + 1) * 4
        size = len(glb(document, picture))
        exact = {"triangles": 2, "surfaces": 1, "materials": 1, "joints": 3, "texture_side": 8,
                 "texture_memory_bytes": memory, "file_bytes": size}
        self.check_model(0, document, picture, limits=exact)
        output = self.check_model(6, document, picture, limits={k: v - 1 for k, v in exact.items()})
        for key, value in exact.items():
            self.assertIn("%s %d is over the limit %d" % (key, value, value - 1), output)

    def test_non_indexed_strips_and_fans(self):
        for mode, corners, triangles in ((4, 6, 2), (5, 6, 4), (6, 5, 3), (5, 1, 0)):
            with self.subTest(mode=mode, corners=corners):
                output = self.check_model(0, model(meshes=mesh(mode=mode),
                                                   accessors=[{"count": corners}]))
                self.assertIn("triangles=%d," % triangles, output)

    def test_instancing_is_one_draw(self):
        document = model(
            accessors=[{"count": 4}, {"count": 6}, {"count": 50}],
            nodes=[{"mesh": 0, "extensions": {"EXT_mesh_gpu_instancing":
                                              {"attributes": {"TRANSLATION": 2}}}}],
            extensionsRequired=["EXT_mesh_gpu_instancing"])
        output = self.check_model(0, document)
        self.assertIn("triangles=100, surfaces=1,", output)
        self.assertIn("EXT_mesh_gpu_instancing", output)

    def test_counts_default_scene_only(self):
        document = model(scene=1, scenes=[{"nodes": [1, 2]}, {"nodes": [0]}],
                         nodes=[{"mesh": 0}, {"mesh": 0}, {"mesh": 0}])
        output = self.check_model(0, document)
        self.assertIn("triangles=2, surfaces=1,", output)
        self.assertIn("default scene", output)

    def test_external_files(self):
        document = model(images=[{"uri": "tex%20a.png"}], textures=[{"source": 0}],
                         buffers=[{"uri": "data.bin", "byteLength": 4}])
        self.file("data.bin", b"1234")
        self.assertIn("external file is missing", self.check_model(2, document))
        picture = png(4, 4)
        self.file("tex a.png", picture)
        output = self.check_model(0, document)
        self.assertIn("texture_side=4,", output)
        self.assertIn("file_bytes=%d" % (len(glb(document)) + 4 + len(picture)), output)
        self.file("data.bin", b"12")
        self.assertIn("truncated", self.check_model(2, document))

    def test_external_files_outside_the_model_folder_are_not_read(self):
        outside = self.file("secret.png", png(4, 4))
        inner = self.root / "models" / "m.glb"
        (inner.parent / "sub").mkdir(parents=True)
        (inner.parent / "link.png").symlink_to(outside)
        for uri in ("../secret.png", str(outside), "file://" + str(outside), "%2e%2e/secret.png",
                    "C:\\secret.png", "link.png", "/dev/zero", "sub"):
            with self.subTest(uri=uri):
                self.file("models/m.glb", glb(model(images=[{"uri": uri}], textures=[{"source": 0}])))
                output = self.run_check(2, inner)
                self.assertIn("external file", output)
                self.assertNotIn("texture_side", output)

    def test_data_uri_and_webp_fallback(self):
        def uri(data):
            return {"uri": "data:image/x;base64," + base64.b64encode(data).decode()}
        for base, web in ((64, 16), (16, 64), (16, 16)):
            with self.subTest(base=base, web=web):
                document = model(images=[uri(png(base, base)), uri(webps(web, web)["lossless"])],
                                 textures=[{"source": 0, "extensions": {"EXT_texture_webp": {"source": 1}}}])
                side = max(base, web)
                memory = 21844 if side == 64 else 1364
                output = self.check_model(6 if side > 32 else 0, document,
                                          limits={"texture_side": 32, "texture_memory_bytes": memory})
                self.assertIn(f"texture_side={side}, texture_memory_bytes={memory},", output)
                self.check_model(6, document, limits={"texture_memory_bytes": memory - 1})

    def test_texture_memory_uses_whole_paths_and_counts_shared_images_once(self):
        for name, data in (("big.png", png(64, 64)), ("small.png", png(16, 16)),
                           ("small.webp", webps(16, 16)["lossless"]),
                           ("big.webp", webps(64, 64)["lossless"])):
            self.file(name, data)
        document = model(images=[{"uri": name} for name in
                                 ("big.png", "small.png", "small.webp", "big.webp")],
                         textures=[{"source": 0, "extensions": {"EXT_texture_webp": {"source": 2}}},
                                   {"source": 1, "extensions": {"EXT_texture_webp": {"source": 3}}},
                                   {"source": 1}])
        # PNG uses both PNGs. WebP also needs small.png for the third texture.
        memory = 21844 + 2 * 1364
        output = self.check_model(0, document, limits={"texture_memory_bytes": memory})
        self.assertIn(f"texture_memory_bytes={memory},", output)

    def test_picture_files(self):
        pictures = {"a.png": png(30, 20), "b.jpg": jpeg(30, 20)}
        pictures.update({name + ".webp": data for name, data in webps(30, 20).items()})
        for name, data in pictures.items():
            with self.subTest(name):
                path = self.file(name, data)
                output = self.run_check(6, path, limits={"texture_side": 29, "triangles": 0})
                self.assertIn("texture_side 30 is over the limit 29", output)
                path.write_bytes(data[:-3])
                self.assertIn("truncated", self.run_check(2, path, limits={"texture_side": 99}))

    def test_patterns_assign_classes(self):
        self.file("set/props/crate.glb", glb(model()))
        self.file("set/ui/icon.PNG", png(8, 8))
        self.file("set/notes.txt", b"ignored")
        classes = {"prop": {"files": ["props/*.glb"], "limits": {"triangles": 2}},
                   "icon": {"files": ["ui/*.PNG"], "limits": {"texture_side": 4}}}
        output = self.run_check(6, self.root / "set", budget={"note": "x", "classes": classes},
                                forced=False)
        self.assertIn("crate.glb [prop]", output)
        self.assertIn("texture_side 8 is over the limit 4 of class icon", output)
        classes["icon"]["files"].append("props/*")
        output = self.run_check(2, self.root / "set", budget={"classes": classes}, forced=False)
        self.assertIn("several classes", output)

    def test_unknown_class(self):
        path = self.file("m.glb", glb(model()))
        budget = {"classes": {"other": {"files": ["x/*.glb"], "limits": {"triangles": 1}}}}
        self.assertIn("unknown class", self.run_check(2, path, budget=budget, forced=False))
        self.assertIn("unknown class", self.run_check(2, path, budget=budget))

    def test_bad_budget_file(self):
        path = self.file("m.glb", glb(model()))
        for name, entry in (("unknown key trianges", {"limits": {"trianges": 1}}),
                            ("unknown key limit", {"limit": {"triangles": 1}}),
                            ("no limit", {"limits": {}}),
                            ("whole number", {"limits": {"triangles": "9"}}),
                            ("list of patterns", {"files": "*.glb", "limits": {"triangles": 9}})):
            with self.subTest(name):
                output = self.run_check(2, path, budget={"classes": {"prop": entry}})
                self.assertIn(name, output)
        self.run_check(2, path, budget={"classes": {}})

    def test_limit_that_cannot_apply(self):
        path = self.file("a.png", png(2, 2))
        self.assertIn("no limit that applies", self.run_check(2, path, limits={"triangles": 1}))

    def test_nothing_to_check(self):
        (self.root / "empty").mkdir()
        self.assertIn("no model or picture", self.run_check(2, self.root / "empty"))
        self.assertIn("no such file", self.run_check(2, self.root / "missing.glb"))
        self.file("kit/scene.gltf", b"{}")
        self.assertIn("cannot be checked", self.run_check(2, self.root / "kit"))

    def test_linked_folder_is_not_silently_skipped(self):
        self.file("shared/big.png", png(4096, 4))
        self.file("assets/small.png", png(4, 4))
        (self.root / "assets/linked").symlink_to(self.root / "shared", target_is_directory=True)
        self.assertIn("linked folder is not searched", self.run_check(2, self.root / "assets"))

    def test_unreadable_and_truncated_models(self):
        good = glb(model())
        for data in (b"", b"not a model at all, just text", good[:-5], good[:14]):
            with self.subTest(len(data)):
                self.run_check(2, self.file("m.glb", data))
        short = model(buffers=[{"byteLength": 4}], bufferViews=[{"buffer": 0, "byteLength": 9}])
        self.assertIn("truncated", self.check_model(2, short, b"1234"))
        for broken in (model(nodes=[]), model(nodes=[{"mesh": -1}]), model(scenes=[]),
                       model(nodes=[{"children": [0]}]), model(corners=5)):
            with self.subTest(broken=broken):
                self.check_model(2, broken)

    def test_counts_that_cannot_be_trusted(self):
        draco = model(meshes=mesh(extensions={"KHR_draco_mesh_compression": {}}),
                      extensionsRequired=["KHR_draco_mesh_compression"])
        self.assertIn("Draco", self.check_model(2, draco))
        self.assertIn("mode 1", self.check_model(2, model(meshes=mesh(mode=1))))
        unknown = model(extensionsRequired=["VENDOR_packed_mesh"])
        self.assertIn("VENDOR_packed_mesh", self.check_model(2, unknown))

    def test_all_problems_are_listed(self):
        files = [self.file("big.glb", glb(model(corners=30))), self.file("bad.glb", b"x"),
                 self.file("cut.png", png(4, 4)[:20]), self.root / "gone.glb"]
        output = self.run_check(2, *files, limits={"triangles": 1, "file_bytes": 10**6})
        self.assertIn("triangles 10 is over the limit 1", output)
        for name in ("bad.glb", "cut.png", "gone.glb"):
            self.assertIn(name, output)


if __name__ == "__main__":
    unittest.main()
