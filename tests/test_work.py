"""Replay interrupted and invalid work across independent processes."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/work.py"


class WorkTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / ".gamefactory/work/sample.json"

    def run_step(self, action, *args, fail=False, data=None):
        before = self.path.read_bytes() if self.path.exists() else None
        result = subprocess.run([sys.executable, str(SCRIPT), action, "sample", *args],
                                input=json.dumps(data), capture_output=True, text=True, cwd=self.root)
        self.assertEqual(result.returncode != 0, fail, result.stderr)
        if fail:
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(before, self.path.read_bytes() if self.path.exists() else None)
        return result.stdout

    def test_discover_open_work_without_writing(self):
        def pending():
            return subprocess.check_output([sys.executable, str(SCRIPT), "pending"],
                                           cwd=self.root, text=True)
        self.assertEqual(pending(), "")
        self.assertFalse(self.path.parent.exists())
        self.run_step("start", "plan")
        self.run_step("pass", "scope", "lead", "goal")
        self.assertEqual(pending(), "sample plan proposal\n")
        self.run_step("pass", "proposal", "lead", "draft")
        self.assertEqual(pending(), "")

    def test_changed_route_cannot_reuse_old_evidence(self):
        self.run_step("start", "content")
        record = json.loads(self.path.read_text())
        record["steps"].remove("brief-review")
        self.path.write_text(json.dumps(record))
        self.run_step("status", fail=True)

    def test_resume_and_recheck(self):
        self.run_step("start", "content")
        self.run_step("start", "change", fail=True)
        self.run_step("require", "produce", "texture budget")
        for step in ("scope", "quality"):
            self.run_step("pass", step, "art", "document v1")
        self.run_step("pass", "brief", "art", "sketch", fail=True)
        self.run_step("pass", "brief", "art", "sketch", "--version", "v1")
        self.run_step("pass", "produce", "art", "render", fail=True)
        self.run_step("pass", "brief-review", "ART", "approved", "--version", "v1", fail=True)
        self.run_step("pass", "brief-review", "editor", "approved", "--version", "v2", fail=True)
        self.run_step("pass", "brief-review", "editor", "approved", "--version", "v1")
        self.assertIn("texture budget", self.run_step("status"))
        self.run_step("pass", "produce", "art", "render", "--version", "v2", fail=True)
        self.run_step("pass", "produce", "art", "render", "256 px", "--version", "v2")
        self.run_step("pass", "integrate", "lead", "scene", "--version", "build3")
        self.run_step("pass", "test", "lead", "played", "--version", "v2", fail=True)
        self.run_step("pass", "test", "lead", "played", "--version", "build3")
        for actor in ("art", "lead", " Editor "):
            self.run_step("pass", "result-review", actor, "approved", "--version", "build3", fail=True)
        self.run_step("pass", "result-review", "tester", "approved", "--version", "v2", fail=True)
        self.run_step("pass", "result-review", "tester", "approved", "--version", "build3")
        self.run_step("reopen", "brief")
        state = json.loads(self.path.read_text())
        self.assertEqual([x["step"] for x in state["done"]], ["scope", "quality"])
        self.assertIn("produce", state["required"])

    def test_launch_requires_independent_inputs(self):
        settings = {"model": "middle", "effort": "medium"}
        self.run_step("start", "assignment")
        self.run_step("pass", "scope", "lead", "test")
        self.run_step("pass", "prepare", "lead", "brief", data=settings)
        for actual in ({"message": "test"}, dict(settings, effort="low")):
            self.run_step("pass", "launch", "lead", "test", data=actual, fail=True)
        self.run_step("pass", "launch", "lead", "test", data=settings)
        self.assertIn("Pending: verify", self.run_step("status"))

    def test_versioned_change_requires_a_matching_retest(self):
        self.run_step("start", "change")
        self.run_step("pass", "scope", "lead", "adjust navigation")
        self.run_step("pass", "implement", "owner", "new binding", "--version", "build2")
        self.run_step("pass", "test", "owner", "old test", "--version", "build1", fail=True)
        self.run_step("pass", "test", "owner", "unknown build", fail=True)
        self.run_step("pass", "test", "owner", "tested binding", "--version", "build2")
        self.run_step("reopen", "implement")
        self.run_step("pass", "implement", "owner", "fix focus", "--version", "build3")
        self.run_step("pass", "test", "owner", "stale test", "--version", "build2", fail=True)
        self.run_step("pass", "test", "owner", "retested", "--version", "build3")
        result = self.run_step("pass", "handover", "lead", "ready")
        self.assertIn("Pending: none", result)

    def test_remaining_routes(self):
        for route, blocked in [("change", "handover"), ("cast", "qualify"),
                               ("review", "verdict"), ("partial", "report"), ("plan", "proposal")]:
            with self.subTest(route=route):
                self.run_step("start", route)
                self.run_step("pass", "scope", "owner", " ", fail=True)
                self.run_step("pass", blocked, "owner", "too early", fail=True)
                for step in json.loads(self.path.read_text())["steps"]:
                    self.run_step("pass", step, "owner", "evidence")
                self.assertIn("Pending: none", self.run_step("status"))
                self.path.unlink()

    def test_line_needs_checked_script_and_different_listener(self):
        self.run_step("start", "line")
        for step in ("scope", "authorization"):
            self.run_step("pass", step, "lead", "permission")
        self.run_step("pass", "render", "voice", "take", "--version", "t1", fail=True)
        self.run_step("pass", "script", "author", "line", "--version", "s1")
        self.run_step("pass", "script-review", "author", "ok", "--version", "s1", fail=True)
        self.run_step("pass", "script-review", "reader", "ok", "--version", "s1")
        self.run_step("pass", "render", "voice", "take", "--version", "t1")
        for actor in ("author", "reader", "voice"):
            self.run_step("pass", "listen", actor, "heard", "--version", "t1", fail=True)
        self.run_step("pass", "listen", "listener", "heard", "--version", "t2", fail=True)
        self.run_step("pass", "listen", "listener", "heard", "--version", "t1")

    def test_small_jobs_keep_reviews_and_versions_with_one_director(self):
        for route in ("asset", "content", "line"):
            with self.subTest(route=route):
                self.run_step("start", route, "--small")
                record = json.loads(self.path.read_text())
                self.assertIs(record["small"], True)
                version = None
                for step in record["steps"]:
                    if step in ("brief", "script", "produce", "integrate", "render"):
                        version = step + "-1"
                    if step in ("brief-review", "script-review", "listen", "result-review", "test"):
                        self.run_step("pass", step, "director", "old", "--version", "old", fail=True)
                    args = ["--version", version] if version and step != "handover" else []
                    self.run_step("pass", step, "director", "observed", *args)
                self.assertIn("Pending: none", self.run_step("status"))
                self.path.unlink()

    def test_small_is_explicit_and_only_at_start_for_supported_routes(self):
        self.run_step("start", "assignment", "--small", fail=True)
        self.run_step("start", "asset")
        self.run_step("pass", "scope", "director", "goal", "--small", fail=True)
        record = json.loads(self.path.read_text())
        record["small"] = "false"
        self.path.write_text(json.dumps(record))
        self.run_step("status", fail=True)

    def test_asset_checks_export_without_claiming_integration(self):
        self.run_step("start", "asset")
        for step in ("scope", "quality"):
            self.run_step("pass", step, "lead", "approved")
        for step, actor, version in [("brief", "author", "v1"), ("brief-review", "reader", "v1"),
                                     ("produce", "maker", "v2"), ("test", "maker", "v2")]:
            self.run_step("pass", step, actor, "checked", "--version", version)
        self.run_step("pass", "result-review", "author", "view", "--version", "v2", fail=True)
        result = self.run_step("pass", "result-review", "other", "view", "--version", "v2")
        self.assertIn("Pending: handover", result)

    def test_pending_reports_stale_records_and_keeps_looking(self):
        self.run_step("start", "plan")
        stale = self.path.with_name("a.json")
        stale.write_text('{"route":"content","steps":["scope"]}')
        broken = self.path.with_name("b.json")
        broken.write_text("{")
        result = subprocess.run([sys.executable, str(SCRIPT), "pending"], cwd=self.root,
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sample plan scope", result.stdout)
        self.assertIn("a.json", result.stderr)
        self.assertIn("b.json", result.stderr)
        self.assertEqual(broken.read_text(), "{")

    def test_restricted_setting_does_not_skip_the_other_check(self):
        self.run_step("start", "assignment")
        self.run_step("pass", "scope", "lead", "test")
        planned = {"effort": "low", "unavailable": {"model": "inherited"}}
        self.run_step("pass", "prepare", "lead", "brief", data=planned)
        self.run_step("pass", "launch", "lead", "test", data=planned, fail=True)
        self.run_step("pass", "launch", "lead", "test", data={}, fail=True)
        self.run_step("pass", "launch", "lead", "test", data={"effort": "low"})
        self.assertIn("inherited", self.run_step("status"))

    def test_routes_match_published_steps(self):
        guide = SCRIPT.parents[1] / "WORKFLOW.md"
        documented = {}
        for line in guide.read_text().splitlines():
            if line.startswith("| "):
                route, steps = [cell.strip() for cell in line.strip("|").split("|")]
                if route.islower():
                    documented[route] = steps.split()
        self.assertEqual(set(documented), {"plan", "change", "content", "asset", "review",
                                           "partial", "line", "cast", "assignment"})
        for route, expected in documented.items():
            self.run_step("start", route)
            self.assertEqual(json.loads(self.path.read_text())["steps"], expected)
            self.path.unlink()
