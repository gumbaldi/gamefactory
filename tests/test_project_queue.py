"""Run shared queue operations as separate processes and verify a fresh clone."""
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/game-factory"
QUEUE = SKILL / "scripts/project_queue.py"
HANDOFF = SKILL / "scripts/check_handoff.py"
CLOSE = ["close", "F1", "b2", "tester", "PASS", "Prompt visible on arrival",
         "PASS", "Return path unchanged", "Turn 5 replay at 12 seconds"]


class ProjectTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.game = self.root / "game"
        self.game.mkdir()
        self.git("init", "--quiet")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        self.q("init", "map", "travel", "sound")
        self.queue = self.game / "docs/work-queue"
        self.active = self.queue / "active.json"
        self.closed = self.queue / "archive/F1/1.json"

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.game, text=True).strip()

    def commit(self):
        self.git("add", ".")
        self.git("commit", "--quiet", "-m", "Record project state")
        return self.git("rev-parse", "HEAD")

    def cli(self, script, *args, code=0):
        result = subprocess.run([sys.executable, "-B", str(script), *args], cwd=self.game,
                                text=True, capture_output=True)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.returncode, code, (args, result.stderr, result.stdout))
        return result.stdout

    def q(self, *args, code=0):
        return self.cli(QUEUE, *args, code=code)

    def add(self):
        self.q("add", "F1", "design", "review 1", "Hidden prompt", "Check arrival", "map")

    def retest(self):
        self.add()
        self.q("start", "F1", "artist")
        self.q("retest", "F1", "b2")

    def test_published_example_replays(self):
        examples = (SKILL / "RECORDS.md").read_text().split("## Shared queue")[1]
        raw = "".join(block.split("```")[0] for block in examples.split("```text\n")[1:])
        self.game = self.root / "other"
        self.game.mkdir()
        for line in raw.splitlines():
            self.q(*shlex.split(line))
        self.assertEqual(json.loads(self.q("show", "F01"))["cycle"], 2)

        self.assertIn("T1 VERIFY", self.q("status", "board"))
        self.assertIn("T2 OPEN", self.q("status", "board"))
        self.assertIn("F02 OPEN finding later art", self.q("status", "later"))

    def test_follow_up_survives_acceptance_and_blocks_on_new_evidence(self):
        self.prepare_chain()
        self.q("close", "P1", *CLOSE[2:])
        self.q("register", "later")
        self.q("add", "F2", "art", "map inspection", "Frame gap outside legend, text clear",
               "Review at next layout change", "later")
        base = self.commit()
        gate = ["gate", "map", "--expect", "P1:D1", "D1:T1", "--base", base]
        self.q(*gate)
        self.assertIn("F2 OPEN", self.q("gate", "all", code=1))
        self.q("gate", "map", "--expect", "F2", code=2)
        self.q("include", "F2", "map", "travel")
        self.assertIn("F2 OPEN", self.q(*gate, code=1))
        self.q("gate", "travel", code=1)
        self.q("gate", "sound")
        self.q("reopen", "P1", "1", "Gap hides route hint in night mode")
        self.q("require", "P1", "F2")
        self.q("start", "P1", "team")
        self.q("submit", "P1", "b2")
        self.q("close", "P1", *CLOSE[2:], code=2)
        self.accept_again("F2")
        self.q("close", "P1", *CLOSE[2:])
        self.q(*gate, "--expect", "P1:F2")
        proof = json.loads(self.q("show", "F2", "--cycle", "1"))
        self.assertEqual(proof["scopes"], ["later", "map", "travel"])
        self.assertEqual(proof["source"], "map inspection")

    def test_progress_compares_selected_pending_findings_once(self):
        self.add()
        self.q("include", "F1", "travel")
        self.q("add", "F2", "art", "map", "Small label", "Check zoom", "map")
        self.q("add", "T1", "qa", "plan", "Check exits", "Try both", "map", "--kind", "test")
        self.q("add", "F3", "art", "sign", "Faint tick", "View at night", "sound")
        base = self.commit()
        self.q("start", "F1", "artist")
        self.q("retest", "F1", "b2")
        self.q("block", "F1", "Missing device", "Device available")
        self.accept_again("F2")
        self.q("include", "F3", "travel", "map")
        self.q("add", "F4", "art", "map", "Wrong sign", "Check direction", "travel")
        self.q("add", "F5", "audio", "sound", "Missing cue", "Listen", "sound")
        gate = ["gate", "map", "travel", "--base", base]
        self.assertIn("Pending findings 2 -> 3 (2 entered, 1 closed)", self.q(*gate, code=1))
        self.assertIn("Pending findings 1 -> 2 (1 entered, 0 closed)",
                      self.q("gate", "sound", "--base", base, code=1))
        self.assertNotIn("Pending findings", self.q("status"))
        second = self.commit()
        self.q("reopen", "F2", "1", "Label hidden again")
        self.assertIn("Pending findings 2 -> 4 (2 entered, 0 closed)", self.q(*gate, code=1))
        self.assertIn("Pending findings 3 -> 4 (1 entered, 0 closed)",
                      self.q("gate", "map", "travel", "--base", second, code=1))
        self.q("resume", "F1")
        self.q(*CLOSE)
        self.assertIn("Pending findings 2 -> 2 (1 entered, 1 closed)",
                      self.q("gate", "map", "--base", second, code=1))

    def test_progress_never_treats_a_dropped_finding_as_a_closure(self):
        self.retest()
        base = self.commit()
        working = self.active.read_bytes()
        data = json.loads(working)
        data["items"].clear()
        self.active.write_text(json.dumps(data))
        gate = ["gate", "all", "--base", base]
        self.assertNotIn("Pending findings", self.q(*gate, code=2))
        self.active.write_bytes(working)
        self.q(*CLOSE)
        self.assertIn("Pending findings 1 -> 0 (0 entered, 1 closed)", self.q(*gate))

    def test_interruption_preserves_promises_and_returns_across_processes(self):
        for uid, kind in [("P1", "task"), ("T1", "test"), ("A1", "assignment"),
                          ("D1", "delivery"), ("R1", "decision")]:
            self.q("add", uid, "director", "plan", "Validate " + uid, "Review result",
                   "map", "--kind", kind)
        self.q("start", "P1", "director")
        self.q("start", "A1", "artist")
        self.q("require", "P1", "A1")
        self.q("require", "P1", "T1")
        self.q("block", "R1", "Waiting for choice", "When owner decides")
        self.q("submit", "A1", "b2")
        self.add()
        self.q("start", "F1", "tester")
        self.q("retest", "F1", "b2")
        self.assertIn("P1 ACTIVE", self.q("status", "--owner", "director", "--state", "ACTIVE"))
        self.assertIn("A1 VERIFY", self.q("status", "--state", "VERIFY"))
        self.assertIn("F1 RETEST", self.q("status", "--state", "RETEST"))
        self.assertIn("R1 BLOCKED", self.q("status", "--state", "BLOCKED"))
        self.q("gate", "map", "--owner", "artist", code=2)
        self.q("gate", "map", "--expect", "P1", "T1", "A1", "D1", "R1", "F1", code=1)

    def test_requirements_hold_the_parent_until_verified(self):
        self.q("add", "P1", "art", "plan", "Show score", "Read score", "map", "--kind", "task")
        self.q("add", "T1", "qa", "plan", "Test score", "View score", "travel", "--kind", "test")
        self.q("require", "P1", "T1", code=2)
        self.q("include", "T1", "map")
        self.q("require", "P1", "T1")
        self.q("require", "P1", "P1", code=2)
        self.q("require", "P1", "T1", code=2)
        self.q("require", "P1", "missing", code=2)
        self.q("include", "P1", "travel")
        self.q("require", "T1", "P1", code=2)
        for uid in ("P1", "T1"):
            self.q("start", uid, "worker")
            self.q("submit", uid, "b2")
        self.q("close", "P1", *CLOSE[2:], code=2)
        self.q("close", "T1", *CLOSE[2:])
        self.q("close", "P1", *CLOSE[2:])
        self.q("gate", "map", "--expect", "P1", "T1")
        self.q("gate", "sound", "--expect", "P1", code=2)
        self.q("gate", "map", "--expect", "P1", "T1", "T2", code=2)
        self.q("reopen", "T1", "1", "New score scale")
        self.q("gate", "map", "--expect", "P1", "T1", code=1)

        self.q("start", "T1", "worker")
        self.q("submit", "T1", "b3")
        self.q("close", "T1", "b3", *CLOSE[3:])
        self.q("gate", "map", "--expect", "P1", code=2)
        self.q("reopen", "P1", "1", "Dependency changed")
        self.q("start", "P1", "worker")
        self.q("submit", "P1", "b2")
        self.q("close", "P1", *CLOSE[2:], code=2)
        self.q("return", "P1", "Old build")
        self.q("start", "P1", "worker")
        self.q("submit", "P1", "b3")
        self.q("close", "P1", "b3", *CLOSE[3:])
        self.q("gate", "map", "--expect", "P1")

    def test_missing_promised_test_even_with_empty_active_queue(self):
        self.assertIn("--expect", self.q("gate", "map"))
        self.q("gate", "map", "--expect", "missing-test", code=2)
        self.q("gate", "map", "--expect", "../outside", code=2)
        self.retest()
        self.q(*CLOSE)
        self.q("gate", "map", "--expect", "missing-test", "--expect", "F1", code=2)

    def test_present_ids_do_not_establish_a_planned_dependency(self):
        for uid, kind, build in [("P1", "task", "b2"), ("T1", "test", "b1")]:
            self.q("add", uid, "team", "plan", "Arrival " + uid, "Check arrival", "map",
                   "--kind", kind)
            self.q("start", uid, "team")
            self.q("submit", uid, build)
            self.q("close", uid, build, *CLOSE[3:])
        self.q("gate", "map", "--expect", "P1", "T1")
        self.q("gate", "map", "--expect", "P1:T1", code=2)
        self.q("reopen", "P1", "1", "Check mandatory test")
        self.q("reopen", "T1", "1", "Test new build")
        self.q("require", "P1", "T1")
        self.q("gate", "map", "--expect", "P1:T1", code=1)
        self.accept_again("T1")
        self.accept_again("P1")
        self.q("gate", "map", "--expect", "P1:T1", "P1")
        self.q("gate", "map", "--expect", "T1:P1", code=2)
        self.q("gate", "map", "--expect", "P1:", code=2)
        self.q("gate", "map", "--expect", "P1:T1:extra", code=2)

    def prepare_chain(self, *, close_delivery=True):
        for uid, kind in [("P1", "task"), ("D1", "delivery"), ("T1", "test")]:
            self.q("add", uid, "team", "plan", "Arrival " + uid, "Check arrival", "map",
                   "--kind", kind)
            self.q("start", uid, "team")
            self.q("submit", uid, "b2")
        self.q("require", "P1", "D1")
        self.q("require", "D1", "T1")
        self.q("close", "T1", *CLOSE[2:])
        if close_delivery:
            self.q("close", "D1", *CLOSE[2:])

    def accept_again(self, uid):
        self.q("start", uid, "team")
        self.q("submit", uid, "b2")
        self.q("close", uid, *CLOSE[2:])

    def test_open_grandchild_blocks_closure_through_archived_delivery(self):
        self.prepare_chain()
        self.q("reopen", "T1", "1", "Missed a route")
        before = self.active.read_bytes()
        self.q("close", "P1", *CLOSE[2:], code=2)
        self.assertEqual(self.active.read_bytes(), before)
        self.assertFalse((self.queue / "archive/P1").exists())
        self.q("gate", "map", "--expect", "P1", code=1)
        self.accept_again("T1")
        self.q("close", "P1", *CLOSE[2:], code=2)
        self.q("reopen", "D1", "1", "Check added route")
        self.accept_again("D1")
        self.q("close", "P1", *CLOSE[2:])
        self.q("gate", "map", "--expect", "P1")

    def test_repeated_test_invalidates_archived_consumers_even_on_same_build(self):
        self.prepare_chain()
        self.q("close", "P1", *CLOSE[2:])
        self.q("reopen", "T1", "1", "Missed a route")
        self.q("gate", "map", "--expect", "P1", code=1)
        self.accept_again("T1")
        self.q("gate", "map", "--expect", "P1", code=2)
        self.q("gate", "sound")
        self.q("gate", "map", "--expect", "T1")
        self.q("reopen", "D1", "1", "Check new test")
        self.accept_again("D1")
        self.q("gate", "map", "--expect", "P1", code=2)
        self.q("reopen", "P1", "1", "Check new delivery")
        self.accept_again("P1")
        self.q("gate", "map", "--expect", "P1")

    def test_cycle_through_archived_delivery_rejected_before_save(self):
        self.prepare_chain()
        self.q("reopen", "T1", "1", "Missed a route")
        before = self.active.read_bytes()
        self.q("require", "T1", "P1", code=2)
        self.assertEqual(self.active.read_bytes(), before)

    def test_archived_dependencies_must_cover_every_consumer_scope(self):
        self.prepare_chain()
        self.q("include", "P1", "travel", code=2)
        data = json.loads(self.active.read_text())
        data["items"]["P1"]["scopes"].append("travel")
        self.active.write_text(json.dumps(data))
        self.q("close", "P1", *CLOSE[2:], code=2)
        self.q("gate", "all", "--expect", "P1", code=2)

    def test_check_archived_edges_against_actual_test_revision_and_cycle(self):
        self.prepare_chain()
        self.q("close", "P1", *CLOSE[2:])
        test = self.queue / "archive/T1/1.json"
        original = test.read_bytes()
        test.write_text(json.dumps(dict(json.loads(original), build="other")))
        self.q("gate", "map", "--expect", "P1", code=2)
        test.write_bytes(original)
        proof = self.queue / "archive/D1/1.json"
        data = json.loads(proof.read_text())
        data["verified_cycles"]["T1"] = True
        proof.write_text(json.dumps(data))
        self.q("gate", "map", "--expect", "P1", code=2)

    def test_base_catches_replaced_proof_and_rollback_to_earlier_approval(self):
        self.retest()
        self.q(*CLOSE)
        self.q("reopen", "F1", "1", "More cases")
        self.accept_again("F1")
        base = self.commit()
        self.q("gate", "map", "--expect", "F1", "--base", base)
        proof = self.closed.with_name("2.json")
        proof.write_text(json.dumps(dict(json.loads(proof.read_text()), evidence="Different clip")))
        self.q("gate", "map", "--expect", "F1", "--base", base, code=2)
        proof.unlink()
        proof.with_suffix(".reopen").unlink()
        self.q("gate", "map", "--expect", "F1", "--base", base, code=2)

    def test_scoped_gates_cross_package_and_unknown(self):
        self.add()
        self.q("register", "lobby")
        self.q("include", "F1", "travel")
        self.q("gate", "map", code=1)
        self.q("gate", "sound", "travel", code=1)
        self.q("gate", "lobby")
        self.q("gate", "map-typo", code=2)
        self.q("gate", "lobby", "typo", code=2)
        self.q("gate", "all", code=1)
        self.q("add", "F2", "art", "r2", "faded", "test", "other", code=2)

    def test_state_transitions_and_negative_verdicts(self):
        self.add()
        self.q(*CLOSE, code=2)
        self.q("retest", "F1", "b2", code=2)
        self.q("start", "F1", "artist")
        self.q("start", "F1", "second", code=2)
        self.q("retest", "F1", "b2")
        before = self.active.read_bytes()
        for index, value in [(2, "stale"), (3, ""), (4, "FAIL"), (6, "FAIL"),
                             (7, "passed"), (7, CLOSE[5]), (8, "unknown")]:
            args = CLOSE.copy()
            args[index] = value
            self.q(*args, code=2)
            self.assertFalse(self.closed.exists())
            self.assertEqual(before, self.active.read_bytes())
        self.q("return", "F1", "Label hidden again")
        self.q("start", "F1", "other")
        self.q("retest", "F1", "b2")
        self.q(*CLOSE)
        self.assertIn("Label hidden again", self.closed.read_text())

    def test_blocked_retest_keeps_build_and_owner(self):
        self.retest()
        self.q("block", "F1", "No hardware", " ", code=2)
        self.q("block", "F1", "No hardware", "Tablet available")
        self.q("gate", "map", code=1)
        self.q(*CLOSE, code=2)
        self.q("resume", "F1")
        item = json.loads(self.q("show", "F1"))
        self.assertEqual((item["owner"], item["state"], item["build"]), ("artist", "RETEST", "b2"))
        self.q(*CLOSE)
        self.q("gate", "map")

    def test_archive_is_cold_and_ids_stay_reserved(self):
        self.retest()
        self.q(*CLOSE)
        self.assertEqual(json.loads(self.q("show", "F1", "--cycle", "1"))["state"], "DONE")
        self.closed.write_text("invalid archive")
        self.assertIn("0 unresolved", self.q("status"))
        self.q("gate", "all")
        self.q("show", "F1", "--cycle", "1", code=2)
        self.q("reopen", "F1", "1", "bad merge", code=2)
        self.q("add", "F1", "design", "r2", "new", "check", "map", code=2)

    def test_compact_summary_pages_and_full_gate(self):
        self.add()
        data = json.loads(self.active.read_text())
        item = data["items"]["F1"]
        data["items"] = {f"T{i}": dict(item, issue="A" * 1000) for i in range(1500)}
        data["items"]["F1"] = dict(item, scopes=["travel"])
        self.active.write_text(json.dumps(data))
        summary = self.q("status")
        self.assertIn("1501 unresolved", summary)
        self.assertIn("offset 3", summary)
        self.assertLess(len(summary), 550)
        self.assertNotIn("F1 ", summary)
        self.assertIn("F1 ", self.q("status", "--offset", "1500"))
        self.assertIn("F1 ", self.q("gate", "travel", code=1))
        self.q("gate", "all", code=1)

    def test_reject_malformed_or_duplicate_fields(self):
        for raw in ('{"scopes":["a"],"items":{},"items":{}}', '{}', '[]',
                    '{"scopes":["a"],"items":{"F1":{}}}', '{"scopes":[],"items":{}}'):
            self.active.write_text(raw)
            self.q("gate", "all", code=2)

    def test_interrupted_close_requires_identical_recovery(self):
        self.retest()
        previous = self.active.read_bytes()
        self.q(*CLOSE)
        proof = self.closed.read_bytes()
        self.active.write_bytes(previous)
        self.q("return", "F1", "different case", code=2)
        self.q(*CLOSE[:-1], "Different evidence", code=2)
        self.q("gate", "all", code=1)
        self.q(*CLOSE)
        self.assertEqual(self.closed.read_bytes(), proof)
        self.q("gate", "all")

    def test_interrupted_reopen_takes_priority_over_retrying_a_close(self):
        self.retest()
        previous = self.active.read_bytes()
        self.q(*CLOSE)
        self.active.write_bytes(previous)
        self.q("reopen", "F1", "1", "New input")
        # A second interruption left the reopen marker and the old active row.
        self.active.write_bytes(previous)
        self.q(*CLOSE, code=2)
        self.q("gate", "map", code=1)
        self.q("reopen", "F1", "1", "Different reason", code=2)
        self.q("reopen", "F1", "1", "New input")
        self.accept_again("F1")
        self.q("gate", "map", "--expect", "F1")

    def test_interrupted_close_after_test_reran_needs_a_fresh_cycle(self):
        self.prepare_chain(close_delivery=False)
        before = self.active.read_bytes()
        self.q("close", "D1", *CLOSE[2:])
        # D1 has a durable receipt but its removal from the active file was lost.
        proof = self.queue / "archive/D1/1.json"
        original = proof.read_bytes()
        self.active.write_bytes(before)
        base = self.commit()
        self.q("reopen", "T1", "1", "Recheck new route")
        self.accept_again("T1")
        self.q("close", "D1", *CLOSE[2:], code=2)
        self.q("gate", "map", "--expect", "P1:D1", "D1:T1", code=1)
        self.q("reopen", "D1", "1", "Required test ran again")
        active = json.loads(self.q("show", "D1"))
        self.assertEqual((active["cycle"], active["state"], active["needs"]), (2, "OPEN", ["T1"]))
        self.q("close", "P1", *CLOSE[2:], code=2)
        self.accept_again("D1")
        self.assertEqual(proof.read_bytes(), original)
        self.assertEqual(json.loads(self.q("show", "D1", "--cycle", "2"))["verified_cycles"], {"T1": 2})
        self.q("close", "P1", *CLOSE[2:])
        self.q("gate", "map", "--expect", "P1:D1", "D1:T1", "--base", base)

    def test_interrupted_retest_cannot_reopen_from_a_conflicting_receipt(self):
        self.retest()
        before = self.active.read_bytes()
        self.q("reopen", "F1", "1", "No receipt", code=2)
        self.q(*CLOSE)
        self.active.write_bytes(before)
        proof = self.closed.read_bytes()
        for key, value in [("build", "other"), ("owner", "new owner"), ("issue", "Other issue"),
                           ("neighbor_result", "FAIL"), ("cycle", 2)]:
            with self.subTest(field=key):
                self.closed.write_text(json.dumps(dict(json.loads(proof), **{key: value})))
                self.q("reopen", "F1", "1", "Changed input", code=2)
                self.assertEqual(self.active.read_bytes(), before)
                self.assertFalse(self.closed.with_name("2.reopen").exists())
        self.closed.write_bytes(proof)
        self.q("reopen", "F1", "1", "Changed input")
        self.q("gate", "map", "--expect", "F1", code=1)
        self.q("reopen", "F1", "1", "Already open", code=2)
        self.accept_again("F1")
        self.q("gate", "map", "--expect", "F1")

    def test_writer_guard_and_paths(self):
        self.retest()
        lock = self.queue / ".writing"
        lock.mkdir()
        self.q(*CLOSE, code=2)
        self.q("gate", "all", code=2)
        lock.rmdir()
        self.q("--dir", "../outside", "init", "test", code=2)
        self.q("show", "../../etc", code=2)
        (self.queue / "archive").symlink_to(self.root, target_is_directory=True)
        self.q(*CLOSE, code=2)
        self.assertFalse((self.root / "F1").exists())

    def test_lost_moved_or_rewritten_active_item(self):
        self.add()
        base = self.commit()
        original = json.loads(self.active.read_text())
        for items in ({}, {"F1": dict(original["items"]["F1"], scopes=["sound"])},
                      {"F1": dict(original["items"]["F1"], issue="Something else")}):
            self.active.write_text(json.dumps(dict(original, items=items)))
            self.q("gate", "map", "--base", base, code=2)

    def test_reopened_cycle_dropped_in_merge(self):
        self.retest()
        base = self.commit()
        self.q(*CLOSE)
        self.q("gate", "all", "--base", base)
        closed = self.active.read_bytes()
        self.q("reopen", "F1", "1", "Font changed")
        self.q("gate", "all", "--base", base, code=1)
        self.active.write_bytes(closed)
        self.q("gate", "all", "--base", base, code=2)

    def test_delivery_on_fresh_clone(self):
        self.retest()
        base = self.commit()
        self.q(*CLOSE)
        self.q("add", "F2", "art", "review 2", "Dim light", "Test indoors", "travel")
        self.q("block", "F2", "No tablet", "Tablet available")
        plan = self.game / "plan.md"
        plan.write_text("Test the travel scope after handoff")
        self.cli(HANDOFF, base, "plan.md", code=1)
        commit = self.commit()
        plan.write_text("Unpublished decision")
        self.cli(HANDOFF, commit, "plan.md", code=1)
        target = self.root / "clone"
        self.git("clone", "--quiet", "--no-local", ".", str(target))
        self.game = target
        self.cli(HANDOFF, commit, "plan.md", "docs/work-queue/active.json",
                 "docs/work-queue/archive/F1/1.json")
        self.q("gate", "map", "--base", base)
        self.assertIn("F2 BLOCKED", self.q("gate", "all", "--base", base, code=1))
        self.q("resume", "F2")
        self.assertEqual(json.loads(self.q("show", "F2"))["state"], "OPEN")
        self.q("reopen", "F1", "1", "Regression")
        self.q("start", "F1", "artist")
        self.q("retest", "F1", "b2")
        self.q(*CLOSE)
        self.q("reopen", "F1", "1", "Wrong cycle", code=2)
        self.q("gate", "map", "--base", base)

    def test_git_check_uses_exact_files_and_revision(self):
        (self.game / "A B.md").write_text("Shared state")
        (self.game / "link").symlink_to("A B.md")
        rev = self.commit()
        self.cli(HANDOFF, rev, "A B.md")
        for path in ["a b.md", "docs", "link", "*.md", "missing"]:
            self.cli(HANDOFF, rev, path, code=1)
        self.cli(HANDOFF, rev, "../file", code=2)
        self.cli(HANDOFF, "not-a-ref", "A B.md", code=2)


if __name__ == "__main__":
    unittest.main()
