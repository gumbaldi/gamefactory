"""Check the design library: complete and short blocks, and an index that matches the files."""
from pathlib import Path
import re
import unittest

LIBRARY = Path(__file__).resolve().parents[1] / "skills/game-factory/references/design-library"
FIELDS = ["Problem", "Use when", "How", "Check in play", "Fails when", "Source"]


def blocks():
    return sorted(p for p in LIBRARY.glob("*.md") if p.name != "index.md")


class DesignLibraryTests(unittest.TestCase):
    def test_blocks_have_all_fields(self):
        self.assertTrue(blocks())
        for block in blocks():
            with self.subTest(block.name):
                parts = re.split(r"^\*\*([^*\n]+):\*\*", block.read_text(encoding="utf-8"), flags=re.M)
                self.assertEqual(parts[1::2], FIELDS)
                for field, text in zip(FIELDS, parts[2::2]):
                    self.assertTrue(text.strip(), field)

    def test_blocks_are_short(self):
        for block in blocks():
            with self.subTest(block.name):
                text = re.sub(r"\]\([^)]*\)", "]", block.read_text(encoding="utf-8"))
                self.assertLessEqual(len(re.findall(r"\w[\w'-]*", text)), 200)

    def test_index_and_files_match(self):
        text = (LIBRARY / "index.md").read_text(encoding="utf-8")
        links = {link.partition("#")[0] for link in re.findall(r"\]\(([^)]+)\)", text)}
        for link in links:
            with self.subTest(link):
                self.assertTrue((LIBRARY / link).is_file())
        self.assertFalse({block.name for block in blocks()} - links)


if __name__ == "__main__":
    unittest.main()
