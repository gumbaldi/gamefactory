"""Tests for check_docs.py on small invented project folders."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/check_docs.py"


class CheckDocs(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.root = self.top / "game"
        (self.root / ".git").mkdir(parents=True)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_check(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                              capture_output=True, text=True)

    def assert_result(self, code, *expected, args=()):
        result = self.run_check(*args)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        for text in expected:
            self.assertIn(text, output)
        return output

    def files(self):
        return {p.relative_to(self.top).as_posix(): p.read_bytes()
                for p in self.top.rglob("*") if p.is_file()}

    def test_clean_project_and_nothing_written(self):
        self.write("docs/index.md", "# Pages\n\n- [State](state.md)\n- [Hero](hero.md#sound)\n")
        self.write("docs/state.md", "# State\n\n[Back](index.md)\n")
        self.write("docs/hero.md", "# Hero\n\n## Sound\n")
        before = self.files()
        self.assert_result(0, "3 pages checked, 0 findings")
        self.assertEqual(self.files(), before)

    def test_dead_link_and_dead_image(self):
        self.write("docs/index.md", "[Gone](gone.md)\n![Map](map.png)\n")
        output = self.assert_result(6, "docs/index.md:1: dead link: gone.md",
                                    "docs/index.md:2: dead link: map.png")
        self.assertIn("2 findings", output)

    def test_dead_link_in_an_unreachable_page(self):
        self.write("docs/index.md", "# Pages\n")
        self.write("docs/lost.md", "[x](gone.md)\n")
        self.assert_result(6, "docs/lost.md:1: dead link: gone.md", "docs/lost.md: unreachable")

    def test_wrong_case(self):
        self.write("docs/index.md", "[Hero](Hero.md)\n")
        self.write("docs/hero.md", "# Hero\n")
        self.assert_result(6, "dead link: Hero.md")

    def test_anchors(self):
        self.write("docs/index.md",
                   "# Pages\n[a](#pages) [b](hero.md#look--feel) [c](hero.md#sound-1)\n"
                   "[d](hero.md#old) [e](hero.md#the-jump_height) [f](hero.md#underlined)\n"
                   "[g](../code.py#L3)\n")
        self.write("docs/hero.md", "## Look & feel\n## Sound\n## Sound\n<a id=\"old\"></a>\n"
                                   "## The `jump_height`\n\nUnderlined\n----------\n")
        self.write("code.py", "")
        self.assert_result(0)
        self.write("docs/index.md", "[x](hero.md#nothing)\n[y](#nowhere)\n")
        self.assert_result(6, "dead link: hero.md#nothing", "dead link: #nowhere")

    def test_percent_encoding_spaces_and_brackets(self):
        self.write("docs/index.md", "[a](old%20mill.md#caf%C3%A9) [b](<old mill.md>)\n"
                                    "[c](crate_(big).md \"a title\")\n")
        self.write("docs/old mill.md", "## Café\n")
        self.write("docs/crate_(big).md", "# Crate\n")
        self.assert_result(0)

    def test_code_and_comments_are_ignored(self):
        self.write("docs/index.md",
                   "```text\n[a](gone.md)\n```\n~~~~\n~~~\n[b](gone.md)\n~~~~\n"
                   "Write `[c](gone.md)` like that.\n\n    [d](gone.md)\n\n<!-- [e](gone.md)\n"
                   "[f](gone.md) -->\n")
        self.assert_result(0, "0 findings")

    def test_indented_list_text_is_not_code(self):
        self.write("docs/index.md", "- item\n\n    [a](gone.md)\n")
        self.assert_result(6, "dead link: gone.md")

    def test_reference_style_links(self):
        self.write("docs/index.md", "[The hero][Hero] and [map][] and [sound].\n\n"
                                    "[hero]: hero.md\n[map]: map.md\n[sound]: <sound.md> \"t\"\n")
        for name in ("hero", "map", "sound"):
            self.write("docs/%s.md" % name, "# x\n")
        self.assert_result(0)
        self.write("docs/index.md", "[unused]: hero.md\n[dead]: gone.md\n[x][dead]\n")
        self.assert_result(6, "docs/index.md:2: dead link: gone.md", "docs/hero.md: unreachable")

    def test_image_inside_a_link_and_chain_of_pages(self):
        self.write("docs/index.md", "[![Icon](icon.png)](places/mill.md)\n")
        self.write("docs/icon.png", "x")
        self.write("docs/places/mill.md", "[Miller](../people/miller.md)\n")
        self.write("docs/people/miller.md", "# Miller\n")
        self.assert_result(0)

    def test_links_to_folders(self):
        self.write("docs/index.md", "[Places](places/) [Art](art)\n")
        self.write("docs/places/index.md", "[Mill](mill.md)\n")
        self.write("docs/places/mill.md", "# Mill\n")
        self.write("docs/art/README.md", "# Art\n")
        self.assert_result(0)
        self.write("docs/index.md", "[Places](places)\n")
        self.assert_result(6, "docs/art/README.md: unreachable")

    def test_orphan_page(self):
        self.write("docs/index.md", "# Pages\n")
        self.write("docs/lost.md", "# Lost\n")
        self.write("docs/.hidden/skipped.md", "[x](gone.md)\n")
        self.write("outside_the_tree.md", "# Not looked at\n")
        output = self.assert_result(6, "docs/lost.md: unreachable")
        self.assertIn("1 findings", output)

    def test_web_links_are_not_checked(self):
        self.write("docs/index.md", "[a](https://example.org/x.md) [b](mailto:a@example.org)\n"
                                    "[c](//example.org/y)\n")
        self.assert_result(0)

    def test_link_outside_the_project_is_reported_and_not_opened(self):
        # The outside page is not valid UTF-8: opening it would end with exit code 2.
        (self.top / "secret.md").write_bytes(b"\xff\xfe")
        self.write("docs/index.md", "[a](../../secret.md#x)\n[b](../../absent.md)\n")
        output = self.assert_result(6, "docs/index.md:1: outside", "docs/index.md:2: outside")
        self.assertNotIn("cannot read", output)

    @unittest.skipUnless(hasattr(os, "symlink"), "needs symlinks")
    def test_symlink_that_leaves_the_project(self):
        (self.top / "secret.md").write_bytes(b"\xff\xfe")
        self.write("docs/index.md", "[a](link.md)\n")
        os.symlink(self.top / "secret.md", self.root / "docs/link.md")
        self.assert_result(6, "outside: link.md")

    def test_link_from_the_project_folder(self):
        self.write("docs/index.md", "[a](/docs/hero.md) [b](/README.md)\n")
        self.write("docs/hero.md", "# Hero\n")
        self.write("README.md", "# Game\n")
        self.assert_result(0)

    def test_word_limits(self):
        self.write("docs/index.md", "[State](state.md)\n" + "word " * 20)
        self.write("docs/state.md", "---\ntype: State\n---\n" + "word | - " * 301)
        self.assert_result(6, "docs/state.md: too long: 301 words, limit 300")
        self.assert_result(0, args=("--state-words", "400"))
        self.assert_result(0, args=("--state-words", "0"))
        self.assert_result(6, "docs/index.md: too long: 21 words, limit 10",
                           args=("--index-words", "10", "--state-words", "0"))

    def test_state_page_elsewhere(self):
        self.write("docs/index.md", "[Now](../NOW.md)\n")
        self.write("NOW.md", "word " * 12)
        self.assert_result(6, "NOW.md: too long",
                           args=("--state", "NOW.md", "--state-words", "10"))

    def test_missing_description(self):
        self.write("docs/index.md", "[a](a.md) [b](b.md) [s](sub/index.md)\n")
        self.write("docs/a.md", "---\ntype: Place\ndescription: Read it for the mill.\n---\n")
        self.write("docs/b.md", "---\ntype: Place\ndescription:\n---\n")
        self.write("docs/sub/index.md", "# Sub\n")
        output = self.assert_result(6, "docs/b.md: no description")
        self.assertIn("1 findings", output)

    def test_no_description_anywhere_is_fine(self):
        self.write("docs/index.md", "[a](a.md)\n")
        self.write("docs/a.md", "# A\n")
        self.assert_result(0)

    def test_bad_input(self):
        self.assert_result(2, "no index page")
        self.write("docs/index.md", "  \n")
        self.assert_result(2, "nothing to check")
        self.write("docs/index.md", "# x\n")
        self.assert_result(2, "no state page", args=("--state", "gone.md"))
        self.assert_result(2, "negative", args=("--index-words", "-1"))
        self.assert_result(2, args=("--unknown",))
        self.assert_result(2, "not inside", args=("--root", str(self.top / "other")))
        (self.root / "docs/bad.md").write_bytes(b"\xff\xfe")
        self.assert_result(2, "cannot read")

    def test_other_index_and_no_git_folder(self):
        (self.root / ".git").rmdir()
        self.write("wiki/start.md", "[a](a.md)\n")
        self.write("wiki/a.md", "# A\n")
        self.assert_result(0, args=("wiki/start.md",))

    def test_help_says_what_is_not_checked(self):
        output = " ".join(self.assert_result(0, args=("--help",)).split())
        self.assertIn("Not checked: whether the content is true or current", output)


if __name__ == "__main__":
    unittest.main()
