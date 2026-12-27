"""Exercise the standalone report generator and the viewer's JavaScript parser."""
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/assets/report.py"
REPORT = runpy.run_path(str(SCRIPT))

STEPS = {
    "docs/STAND.md": "# Expedition\n**Active** [Cross the ridge](routes/day.md#2-cross-the-ridge), R2.\n"
                     "**Boundaries** Wait for the weather report.\n[Plan](PLAN.md)",
    "docs/PLAN.md": "# Expedition\n## First trip\n"
                    "| Step | Start when | Deliver and demonstrate |\n|---|---|---|\n"
                    "| 1 · [Base](routes/day.md#1-base) | Maps ready | Check camp |\n"
                    "| 2 · [Cross the ridge](routes/day.md#2-cross-the-ridge) | Camp ready | Find a safe route |\n\n"
                    "## After the trial\nStep | Depends on | Player outcome\n---|---|---\n"
                    "3 · [Return](routes/end.md#3-return) | Approval | Return safely\n\n"
                    "[Check](quality/FINDINGS.md) [Reference](guide.md)",
    "docs/routes/day.md": "# Guide\nPrivate intro\n## 1 Base\n**R1 · Art.** [Passed](test.md) on version 1.\n"
                          "## 2 Cross the ridge\n1. Read the clouds.\n### Tools\nBring a compass.\n"
                          "<!-- private comment -->\n```\nPrivate example\n```\n## Other\nPrivate appendix",
    "docs/routes/end.md": "## 3 Return\nR3 · Maps. Passed the river last time.\nTry a different route.\n## Extra\nPrivate notes",
    "docs/quality/FINDINGS.md": "ID | State | Package | Finding\n---|---|---|---\nF1 | RETEST | R2 | Bad footing",
    "docs/guide.md": "- [~] Unrelated task",
}


class GeneratorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "Stage & studio's café!"
        self.local = self.root / ".gamefactory"
        self.local.mkdir(parents=True)
        self.script = self.local / SCRIPT.name
        shutil.copy2(SCRIPT, self.script)
        self.output = self.local / "report-current.html"

    def generate(self, *, success=True):
        result = subprocess.run([sys.executable, str(self.script)], cwd=self.root.parent,
                                capture_output=True, timeout=15)
        if not success:
            self.assertNotEqual(result.returncode, 0)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        html = self.output.read_text(encoding="utf-8")
        data = html.split('<script type="application/json" id="snapshot-data">')[1].split("</script>")[0]
        return json.loads(data)

    def test_scoped_reproducible_snapshot_picks_up_edits_and_deletions(self):
        expected = {"PLAN.MD": "- [ ] Task", "docs/nested/STATE.markdown": "# Phase 1\n[Work](../../.gamefactory/work/next.md)",
                    ".gamefactory/work/next.md": "- [~] Next"}
        for name in [*expected, "docs/archive/old.md", "docs/.git/hidden.md", "docs/build/tmp.md",
                     "game/README.md", ".gamefactory/telemetry.json", "other.md/example.md",
                     "docs/notes.md", ".gamefactory/notes.md", "docs/archives/PLAN.md"]:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected.get(name, "- [~] Ignored"), encoding="utf-8")
        snapshot = self.generate()
        self.assertEqual(snapshot["title"], self.root.name)
        self.assertEqual({f["path"]: f["text"] for f in snapshot["files"]}, expected)
        before = self.output.read_bytes()
        self.generate()
        self.assertEqual(self.output.read_bytes(), before)
        (self.root / "PLAN.MD").write_text("- [x] Task", encoding="utf-8")
        (self.local / "work/next.md").unlink()
        docs = {f["path"]: f["text"] for f in self.generate()["files"]}
        self.assertEqual(docs["PLAN.MD"], "- [x] Task")
        self.assertNotIn(".gamefactory/work/next.md", docs)
        self.assertEqual(self.script.read_bytes(), SCRIPT.read_bytes())

    def test_empty_invalid_and_hostile_markdown(self):
        self.assertEqual(self.generate()["files"], [])
        text = "</script><script>throw 1</script>\n- [ ] Trial — 你好"
        (self.local / "state.md").write_text(text, encoding="utf-8-sig")
        (self.root / "tasks.md").write_bytes(b"\xff")
        data = self.generate()
        self.assertEqual(data["files"], [{"path": ".gamefactory/state.md", "text": text}])
        self.assertIn("tasks.md", data["warnings"][0])
        self.assertNotIn("throw 1</script>", self.output.read_text(encoding="utf-8"))

    def test_scratch_checkouts_cannot_supply_the_current_state(self):
        private = self.local / "trial/check/docs"
        private.mkdir(parents=True)
        (private / "STATUS.md").write_text("- Now: Unrelated preview", encoding="utf-8")
        (private / "sample.md").write_text("---\ntype: State\n---\n- Now: Trial", encoding="utf-8")
        (self.local / "todo.md").write_text("- [ ] Review later", encoding="utf-8")
        self.assertEqual([f["path"] for f in self.generate()["files"]], [".gamefactory/todo.md"])
        (self.local / "resume.md").write_text("- Now: Actual handoff", encoding="utf-8")
        self.assertEqual(self.generate()["files"][0]["path"], ".gamefactory/resume.md")

    def test_snapshot_preserves_outline_and_its_planning_condition(self):
        (self.root / "plan.md").write_text(
            "Batch | Steps | Outcome\n---|---|---\nB3 Finale | 9 | Finish the climb\n\n"
            "Provisional until the prototype is approved. Private planning notes.\n\n"
            "Batch | Package order\n---|---\nB3 Finale | Lighting → Route → Music\n",
            encoding="utf-8")
        text = self.generate()["files"][0]["text"]
        self.assertIn("Provisional until the prototype is approved.", text)
        self.assertNotIn("Private planning notes", text)
        self.assertIn("Lighting → Route → Music", text)

    def test_step_snapshot_keeps_only_linked_sections_and_findings(self):
        for path, content in STEPS.items():
            file = self.root / path
            file.parent.mkdir(exist_ok=True, parents=True)
            file.write_text(content, encoding="utf-8")
        files = {f["path"]: f["text"] for f in self.generate()["files"]}
        self.assertIn("Deliver and demonstrate", files["docs/PLAN.md"])
        self.assertIn("Player outcome", files["docs/PLAN.md"])
        self.assertIn("Bring a compass", files["docs/routes/day.md"])
        self.assertIn("Try a different route", files["docs/routes/end.md"])
        self.assertIn("Bad footing", files["docs/quality/FINDINGS.md"])
        self.assertNotIn("docs/guide.md", files)
        self.assertNotIn("private", str(files).lower())


    def test_external_project_uses_its_linked_tables_and_preserves_the_checkout(self):
        project = self.root.parent / "Another game"
        docs = project / "docs"
        (docs / "work").mkdir(parents=True)
        (docs / "overview.md").write_text("---\ntype: State\n---\n[Work](work/index.md#list)", encoding="utf-8")
        (docs / "work/index.md").write_text("| File | Batch | State |\n|---|---|---|\n"
                                            "| [Widgets](widgets.md) | S | In progress |", encoding="utf-8")
        (docs / "work/widgets.md").write_text("# S Design\nPrivate prose\n<!--\n- [~] Draft task\n-->\n"
                                              "| Package | Status |\n|---|---|\n"
                                              "| W1 Shapes | in progress |", encoding="utf-8")
        (docs / "unused.md").write_text("- [~] Unrelated task", encoding="utf-8")
        files = set(docs.rglob("*"))
        subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--no-open",
                        "--project", str(project)], check=True, capture_output=True)
        snapshot = project / ".gamefactory/report-current.html"
        report = snapshot.read_text(encoding="utf-8")
        self.assertIn("W1 Shapes", report)
        self.assertNotIn("Unrelated task", report)
        self.assertNotIn("Private prose", report)
        self.assertNotIn("Draft task", report)
        self.assertEqual(set(docs.rglob("*")), files)
        self.assertEqual(list(snapshot.parent.iterdir()), [snapshot])
        self.assertFalse((project / "build").exists())
        shutil.copy2(SCRIPT, snapshot.parent)
        subprocess.run([sys.executable, str(snapshot.parent / SCRIPT.name)],
                       check=True, capture_output=True)
        self.assertEqual(snapshot.read_text(encoding="utf-8"), report)

    @unittest.skipIf(os.name == "nt", "Symlinks require privileges on Windows")
    def test_external_links_are_skipped(self):
        outside = self.root.parent / "private"
        outside.mkdir()
        (outside / "notes.md").write_text("Private", encoding="utf-8")
        (self.root / "docs").symlink_to(outside, target_is_directory=True)
        (self.local / "state.md").symlink_to(outside / "notes.md")
        self.assertEqual(self.generate()["files"], [])
        self.output.unlink()
        self.output.symlink_to(outside / "notes.md")
        self.assertIn(b"regular file", self.generate(success=False))
        self.assertEqual((outside / "notes.md").read_text(encoding="utf-8"), "Private")

    def test_only_the_script_and_report_are_needed(self):
        self.generate()
        self.assertEqual(set(self.local.iterdir()), {self.script, self.output})
        self.assertIn('<script id="parser">', self.output.read_text(encoding="utf-8"))

    def test_failed_build_preserves_existing_output(self):
        self.output.write_bytes(b"Unrelated file")
        self.assertIn(b"Move the existing", self.generate(success=False))
        self.assertEqual(self.output.read_bytes(), b"Unrelated file")
        self.output.unlink()
        self.generate()
        saved = self.output.read_bytes()
        (self.root / "plan.md").write_text("- [ ] New task", encoding="utf-8")
        with patch("os.replace", side_effect=PermissionError), self.assertRaises(PermissionError):
            REPORT["build"](self.root, self.local)
        self.assertEqual(set(self.local.iterdir()), {self.script, self.output})
        self.assertEqual(self.output.read_bytes(), saved)


@unittest.skipUnless(shutil.which("node"), "JavaScript runtime unavailable")
class ReportTests(unittest.TestCase):
    def analyse(self, files, overview=False):
        code = REPORT["TEMPLATE"].split('<script id="parser">')[1].split('</script>')[0]
        code += 'const files = JSON.parse(require("node:fs").readFileSync(0, "utf8"));\n'
        expression = "project(analyse(files))" if overview else "analyse(files)"
        code += f"process.stdout.write(JSON.stringify({expression}));"
        data = [{"path": path, "text": text} for path, text in files.items()] if isinstance(files, dict) else files
        run = subprocess.run(["node", "-e", code], input=json.dumps(data),
                             capture_output=True, encoding="utf-8", check=True)
        return json.loads(run.stdout)

    def test_step_links_match_exact_section_and_keep_forecasts_unscored(self):
        result = self.analyse(STEPS, overview=True)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for path, content in STEPS.items():
                file = root / path
                file.parent.mkdir(exist_ok=True, parents=True)
                file.write_text(content, encoding="utf-8")
            saved = self.analyse(REPORT["sources"](root)["files"], overview=True)
        for key in ("stages", "tasks", "checks"):
            self.assertEqual(saved[key], result[key])
        self.assertEqual([s["title"] for s in result["stages"]], ["1 · Base", "2 · Cross the ridge", "3 · Return"])
        base, active, later = result["stages"]
        self.assertEqual(base["status"], "Passed")
        self.assertEqual(active["status"], "In progress")
        self.assertEqual(active["need"], "Camp ready")
        self.assertIn("Bring a compass.", active["details"])
        self.assertNotIn("Private appendix", active["details"])
        self.assertEqual(later["section"], "After the trial")
        self.assertEqual(later["need"], "Approval")
        self.assertEqual(later["outcome"], "Return safely")
        self.assertFalse(later.get("status"))
        self.assertEqual(result["tasks"], [])
        self.assertEqual([c["pack"] for c in result["checks"]], ["R2"])
        self.assertEqual(result["state"]["facts"][0]["value"], "Cross the ridge, R2.")

    def test_stage_estimates_and_provisional_sequences_are_not_task_statuses(self):
        plan = ("Batch | Schritte | Ergebnis | Tor\n---|---|---|---\n"
                "P1 Start | 2 | Fight | Verify\nP2 Ending | 12 | Run | Inspect\n"
                "P20 Bonus | 3 | Test | Decision\n\n"
                "Vorläufig bis zur Freigabe. Extra sentence.\n\n"
                "Batch | Reihenfolge der Pakete\n---|---\n"
                "P1 Start | Old route → Old lighting\nP2 Finish | A1 Track → B4 Music\n")
        model = self.analyse({"PLAN.md": plan, "tasks.md": "# P1 Start\n- [~] Launch"}, overview=True)
        first, later, empty = model["stages"]
        self.assertEqual([r["title"] for r in model["tasks"]], ["Launch"])
        self.assertEqual(len(first["items"]), 1)
        self.assertEqual(later["items"], [])
        self.assertEqual(later["steps"], "12")
        self.assertEqual(later["outline"]["text"], "A1 Track → B4 Music")
        self.assertEqual(later["outline"]["condition"], "Vorläufig bis zur Freigabe.")
        self.assertNotIn("outline", empty)

    def test_project_uses_current_packages_and_separates_checks(self):
        files = {
            "docs/STAND.md": "# Test: current state\n**26 December 2026**\n"
                             "- **Focus** First area\n- **Quality decision, 26 December** New materials\n"
                             "[Plan](road.md#order) [Index](work/README.md) [Queue](work/FINDINGS.md)\n"
                             "## Pending user decisions and checks\n- Review the sample.",
            "docs/plan.md": "- [~] Historical work",
            "docs/road.md": "Batch | Observable outcome | Gate\n---|---|---\n"
                            "A1 Arrival | Intro | Test\nA2 Town | Play | Preview\nA3 Finale | Credits | Review",
            "docs/work/README.md": "File | Batch | State\n---|---|---\n[Area](area.md) | A1 and A2 | First pass",
            "docs/work/area.md": "## A1 Arrival\nPackage | Status | Prerequisite\n---|---|---\n"
                                 "X1 Shaders | done | –\nX2 Materials | [in progress](proof.md) | X1\n"
                                 "## A2 Town\nPackage | Status | Prerequisite\n---|---|---\n"
                                 "X3 Signs | wartet | X2\nX4 Lamps | optional | X3",
            "docs/work/FINDINGS.md": "ID | State | Package | Failure and next check\n---|---|---|---\n"
                                     "F1 | ACTIVE | X2 | Too dark\nF2 | RETEST | X3 | Edge pixels",
            "docs/past.md": "- [~] Obsolete",
            ".gamefactory/notes.md": "- [ ] Private note",
        }
        model = self.analyse(files, overview=True)
        self.assertEqual(model["state"]["decisions"], ["Review the sample."])
        self.assertEqual(model["state"]["facts"][-1]["value"], "New materials")
        self.assertEqual([len(s["items"]) for s in model["stages"]], [2, 2, 0])
        self.assertEqual([t["key"] for t in model["tasks"]], ["done", "active", "waiting", "other"])
        self.assertEqual([c["pack"] for c in model["checks"]], ["X2", "X3"])
        self.assertEqual(model["tasks"][2]["need"], "X2")
        del files["docs/work/area.md"]
        missing = self.analyse(files, overview=True)
        self.assertEqual(missing["missing"], ["A1 and A2"])
        self.assertEqual(missing["tasks"], [])

    def test_folder_selection_keeps_private_test_status_out_of_the_plan(self):
        files = {".gamefactory/archive-copy/docs/STATUS.md": "- Now: Preview\n- [~] Old job",
                 ".gamefactory/resume.md": "- Now: Current handoff",
                 ".gamefactory/todo.md": "- [ ] Deferred check"}
        project = self.analyse(files, overview=True)
        self.assertEqual(project["state"]["path"], ".gamefactory/resume.md")
        self.assertEqual([r["key"] for r in project["tasks"]], ["open"])

    def test_state_and_tasks_are_deterministic_with_line_numbers(self):
        files = {
            "docs/state.md": "---\ntype: State\n---\n# Demo: current state\n"
                             "- Now: M2\n- Next: Play the route\n- Blocked: Nothing",
            "docs/review.md": "# Session\r\n- [x] Saved\r\n- [ ] Verify HUD\r\n"
                              "- P1 RETEST Try again\r\n- A1 BLOCKED Missing proof",
            "docs/stand.md": "# Aktuell\n- **Focus** M2\n- **First** Restore the save"
        }
        report = self.analyse(files)
        self.assertEqual(self.analyse(dict(reversed(list(files.items())))), report)
        states = {page["path"]: page["facts"] for page in report["pages"]}
        self.assertEqual([x["value"] for x in states["docs/state.md"]],
                         ["M2", "Play the route", "Nothing"])
        self.assertEqual(states["docs/stand.md"][0]["value"], "M2")
        self.assertEqual([(r["key"], r["line"]) for r in report["rows"]],
                         [("blocked", 5), ("review", 4), ("open", 3), ("done", 2)])

    def test_findings_and_packages_preserve_unknowns_and_original_evidence(self):
        doc = ("| ID | State | Package | Failure and next check | Evidence or blocker |\n"
               "|:--|--|--|--|--:|\n"
               "| F01 | RETEST | U1 | A \\| B | [Trace](check.md) |\n"
               "| F02 | Deferred | U2 | Unclear | |\n"
               "| F03 | Missing cells |\n\n"
               "Folge | Paket | Status | Rollen\n"
               "---|---|---|---\n"
               "1 | U1 Sound | [in progress](audio.md) | Audio\n"
               "2 | U2 Icons | Fertig | Art")
        report = self.analyse({"Plan.md": doc})
        self.assertEqual([r["key"] for r in report["rows"]], ["active", "review", "other", "done"])
        self.assertIn("A | B", report["rows"][1]["title"])
        self.assertIn("Trace", report["rows"][1]["extra"])
        self.assertIn("[Trace](check.md)", report["docs"][0]["lines"][2])
        self.assertIn("Plan.md:5", report["docs"][0]["warnings"][0])

    def test_examples_comments_and_telemetry_are_not_tasks(self):
        doc = ("~~~md\n- [ ] Example\n~~~\n<!--\n- [x] Hidden\n-->\n"
               "| Tick | Status | Heading |\n|---|---|---|\n| 2 | 16 | North |\n\n"
               "| Zustand | Zeit |\n|---|---|\n| Abend | 540 |\n")
        self.assertEqual(self.analyse({"notes.md": doc})["rows"], [])
        self.assertEqual(self.analyse({}), {"pages": [], "rows": [], "docs": []})
