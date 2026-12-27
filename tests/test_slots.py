"""Check durable reservations and competing claims using separate processes."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/slots.py"


class SlotTests(unittest.TestCase):
    def setUp(self):
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.path = Path(area.name) / "shared pool #1.db"

    def call(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.path), *args],
                              text=True, capture_output=True, timeout=15)

    def ok(self, *args):
        result = self.call(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def refused(self, *args):
        result = self.call(*args)
        self.assertNotEqual(result.returncode, 0, args)
        self.assertFalse(result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_six_processes_two_slots_fifo_and_single_claim(self):
        self.ok("init", "left", "right")
        with ThreadPoolExecutor(6) as pool:
            requests = list(pool.map(lambda name: self.ok("request", name, name, "v1"), "abcdef"))
            self.assertEqual(sum(len(r["offers"]) for r in requests), 2)
            jobs = self.ok("status")["jobs"]
            self.assertCountEqual([j["slot"] for j in jobs], ["left", "right"] + [None] * 4)
            first = jobs[0]
            claims = list(pool.map(lambda _: self.call("claim", first["owner"], first["ticket"], "v1"),
                                   range(3)))
            self.assertEqual(sum(r.returncode == 0 for r in claims), 1)
            self.refused("claim", jobs[2]["owner"], jobs[2]["ticket"], "v1")
            for i, job in enumerate(jobs):
                owner, ticket = job["owner"], job["ticket"]
                if i:
                    self.ok("claim", owner, ticket, "v1")
                offers = self.ok("release", owner, ticket)["offers"]
                self.assertEqual([o["ticket"] for o in offers],
                                 [j["ticket"] for j in jobs[i + 2:i + 3]])
            self.assertEqual(self.ok("status")["jobs"], [])

    def test_restart_pause_and_recovery_without_reassigning_live_work(self):
        self.ok("init", "one", "two")
        a, b, c, d = [self.ok("request", name, name, "v1")["ticket"] for name in "abcd"]
        self.ok("claim", "a", a, "v1")
        self.ok("pause")
        self.refused("claim", "b", b, "v1")
        self.refused("request", "e", "e", "v1")
        self.refused("cancel", "a", a)
        self.refused("release", "b", b)
        self.assertEqual(self.ok("release", "a", a)["offers"], [])
        state = self.ok("status")
        self.assertTrue(state["paused"])
        self.assertEqual([job["slot"] for job in state["jobs"]], ["two", None, None])
        self.assertEqual(self.ok("resume")["offers"][0]["ticket"], c)
        self.assertEqual(self.ok("cancel", "b", b)["offers"][0]["ticket"], d)
        self.refused("claim", "b", b, "v1")
        self.ok("cancel", "c", c)
        self.ok("cancel", "d", d)

    def test_observer_reads_only_committed_holders_during_a_write(self):
        self.ok("init", "left")
        key = self.ok("request", "a", "task", "v1")["ticket"]
        connection = sqlite3.connect(self.path)
        try:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("DELETE FROM jobs")
            self.assertEqual(self.ok("status")["jobs"][0]["ticket"], key)
        finally:
            connection.close()
        self.assertEqual(self.ok("claim", "a", key, "v1")["slot"], "left")

    def test_only_matching_holder_and_current_request_can_run_or_release(self):
        self.ok("init", "one")
        key = self.ok("request", "a", "x", "v1")["ticket"]
        self.refused("request", "a", "y", "v1")
        self.refused("request", "b", "x", "v1")
        self.refused("claim", "a", key, "v2")
        self.refused("claim", "b", key, "v1")
        self.ok("claim", "a", key, "v1")
        self.refused("release", "b", key)
        self.ok("release", "a", key)
        another = self.ok("request", "a", "x", "v1")["ticket"]
        self.ok("claim", "a", another, "v1")
        self.refused("release", "a", key)
        self.assertEqual(self.ok("status")["jobs"][0]["ticket"], another)

    def test_watch_drift_and_missing_inputs_with_unaffected_neighbor(self):
        self.ok("init", "one", "two")
        source = self.path.with_name("shared.cfg")
        self.refused("request", "a", "x", "v1", "--watch", str(source))
        source.write_bytes(b"old")
        a = self.ok("request", "a", "x", "v1", "--watch", str(source))["ticket"]
        b = self.ok("request", "b", "y", "v1")["ticket"]
        source.write_bytes(b"new")
        self.assertEqual([j["changed"] for j in self.ok("status")["jobs"]], [[str(source)], []])
        self.refused("claim", "a", a, "v1")
        self.ok("cancel", "a", a)
        a = self.ok("request", "a", "x", "v2", "--watch", str(source))["ticket"]
        self.ok("claim", "a", a, "v2")
        self.ok("claim", "b", b, "v1")
        source.unlink()
        self.assertEqual(self.ok("release", "a", a)["changed"], [str(source)])
        self.assertEqual(self.ok("release", "b", b)["changed"], [])

    def test_no_accidental_initialization_or_overwrite(self):
        self.refused("status")
        self.refused("init", "one", "one")
        self.refused("init", " ")
        self.assertFalse(self.path.exists())
        self.ok("init", "one")
        self.refused("init", "two")
        self.assertEqual(self.ok("status")["slots"], ["one"])
        if os.name == "posix":
            self.assertEqual(self.path.stat().st_mode & 0o077, 0)
            target = self.path
            self.path = target.with_name("link")
            self.path.symlink_to(target)
            self.refused("status")
