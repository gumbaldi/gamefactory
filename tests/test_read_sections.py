"""Verify section selection and the boundary between delivery and application."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


READER = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/read_sections.py"


class ReadingTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name) / "game"
        self.root.mkdir()
        self.page = self.root / "plan.md"
        self.page.write_text(
            "---\ntitle: Plan\n---\n# Game\nIntro\n## Deposit\nPay **once**.\n"
            "```\n## Not a section\n```\n### Exception\nRefund.\n"
            "## Deposit\nPay later.\nOther role\n----------\nOutside.\n", encoding="utf-8")
        self.refs = ["plan.md#deposit", "plan.md#exception"]

    def call(self, *refs, data=None, code=0):
        result = subprocess.run(
            [sys.executable, "-B", str(READER), "--root", str(self.root),
             *(["--check"] if data is not None else []), *refs],
            input=data, capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout if code == 0 else result.stderr

    def test_only_named_sections_and_duplicate_heading(self):
        out = self.call("plan.md#deposit", "plan.md#deposit-1")
        self.assertIn("Pay **once**.", out)
        self.assertIn("Pay later.", out)
        self.assertNotIn("Refund", out)
        self.assertNotIn("Outside", out)
        self.assertIn("Outside", self.call("plan.md#other-role"))
        self.call("plan.md#not-a-section", code=2)

    def test_decisive_section_is_required_even_if_reader_claimed_success(self):
        out = self.call(*self.refs)
        self.call(*reversed(self.refs), data=out)
        for bad in ("", "Read both", self.call(self.refs[0]), out[:-5],
                    out.replace("Refund.", "Keep."), out.replace("plan.md#", "copy.md#")):
            with self.subTest(data=bad):
                self.assertIn(self.refs[1], self.call(*self.refs, data=bad, code=1))
        self.page.write_text(self.page.read_text().replace("Refund.", "Reopen."))
        self.call(*self.refs, data=out, code=1)

    def test_invalid_or_outside_root_is_not_delivered(self):
        outside = self.root.parent / "other.md"
        outside.write_text("# Private\nOther data\n")
        (self.root / "link.md").symlink_to(outside)
        for ref in ("../other.md#private", "link.md#private", "plan.md", "unknown.md#deposit"):
            with self.subTest(ref=ref):
                self.call(self.refs[0], ref, code=2)
