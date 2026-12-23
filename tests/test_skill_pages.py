"""Check that the skills hold the knowledge themselves: links resolve and key pages are close."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/game-factory"
sys.path.insert(0, str(SKILL / "scripts"))
import check_docs  # noqa: E402


def local_links(page):
    """Yield (finding, file or folder, anchor) for every relative link of a page."""
    _, body, first = check_docs.split_header(page.read_text(encoding="utf-8"))
    for _, target, _ in check_docs.links(body, first):
        if target and not target.startswith("//") and ":" not in target:
            kind, path, anchor = check_docs.resolve(page, target, ROOT)
            yield target, kind, path, anchor


class SkillPageTests(unittest.TestCase):
    def test_links_and_anchors_resolve_inside_skills(self):
        for page in sorted((ROOT / "skills").rglob("*.md")):
            for target, kind, path, anchor in local_links(page):
                with self.subTest(page=page.relative_to(ROOT).as_posix(), target=target):
                    self.assertIsNone(kind)
                    self.assertIn(ROOT / "skills", path.parents)
                    if anchor and path.suffix == ".md":
                        self.assertIn(anchor, check_docs.anchors(path))

    def test_key_pages_are_within_two_links(self):
        near, queue = set(), [SKILL / "SKILL.md"]
        for _ in range(2):
            queue = [path for page in queue for _, _, path, _ in local_links(page)
                     if path and path.suffix == ".md"]
            near.update(queue)
        for name in ("engine-choice", "analysis", "free-tools", "style-guide"):
            with self.subTest(name):
                self.assertIn(SKILL / "references" / (name + ".md"), near)


if __name__ == "__main__":
    unittest.main()
