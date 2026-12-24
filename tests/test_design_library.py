"""Check the design library: complete and short blocks and genre cards, and an index that matches the files."""
from pathlib import Path
import re
import unittest

LIBRARY = Path(__file__).resolve().parents[1] / "skills/game-factory/references/design-library"
FIELDS = ["Problem", "Use when", "How", "Check in play", "Fails when", "Source"]
CARD_FIELDS = ["Carried by", "Start with", "Usually without", "Typical mistakes", "First test"]


def blocks():
    return sorted(p for p in LIBRARY.glob("*.md") if p.name != "index.md")


def cards():
    return sorted(LIBRARY.glob("genres/*.md"))


def pages():
    """Every page with the fields and word limit that apply to it."""
    return [(p, FIELDS, 200) for p in blocks()] + [(p, CARD_FIELDS, 140) for p in cards()]


class DesignLibraryTests(unittest.TestCase):
    def test_pages_have_all_fields(self):
        self.assertTrue(blocks())
        self.assertTrue(cards())
        for page, fields, _ in pages():
            with self.subTest(page.name):
                parts = re.split(r"^\*\*([^*\n]+):\*\*", page.read_text(encoding="utf-8"), flags=re.M)
                self.assertEqual(parts[1::2], fields)
                for field, text in zip(fields, parts[2::2]):
                    self.assertTrue(text.strip(), field)

    def test_pages_are_short(self):
        for page, _, words in pages():
            with self.subTest(page.name):
                text = re.sub(r"\]\([^)]*\)", "]", page.read_text(encoding="utf-8"))
                self.assertLessEqual(len(re.findall(r"\w[\w'-]*", text)), words)

    def test_index_and_files_match(self):
        text = (LIBRARY / "index.md").read_text(encoding="utf-8")
        links = {link.partition("#")[0] for link in re.findall(r"\]\(([^)]+)\)", text)}
        for link in links:
            with self.subTest(link):
                self.assertTrue((LIBRARY / link).is_file())
        self.assertFalse({p.relative_to(LIBRARY).as_posix() for p, _, _ in pages()} - links)

    def test_point_and_click_craft_is_reached(self):
        card = (LIBRARY / "genres/adventure-detective.md").read_text(encoding="utf-8")
        check = (LIBRARY.parent / "independent-check.md").read_text(encoding="utf-8")
        for page in ("adventure-controls.md", "stage-picture.md", "wrong-tries.md"):
            with self.subTest(page):
                self.assertIn(f"](../{page})", card)
        for page in ("stage-picture.md", "wrong-tries.md"):
            with self.subTest(check=page):
                self.assertIn(f"](design-library/{page})", check)


if __name__ == "__main__":
    unittest.main()
