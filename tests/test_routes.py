"""Check the finite route model with small synthetic graphs."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/check_routes.py"


class RouteTests(unittest.TestCase):
    def run_graph(self, rows, *goals, code=0):
        with tempfile.TemporaryDirectory() as folder:
            graph = Path(folder) / "routes.csv"
            graph.write_text("source,action,target\n" + rows, encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(graph), "start", *goals],
                                    capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        if code == 2:
            self.assertFalse(result.stdout)
            self.assertTrue(result.stderr)
        else:
            return json.loads(result.stdout)

    def test_optional_path_enters_closed_cycle(self):
        report = self.run_graph("start,wait,start\nstart,take,a\na,enter,b\nb,back,a\n"
                                "start,exit,end\nstart,rush,b\n", "end", code=1)
        self.assertEqual(report["traps"], ["a", "b"])
        self.assertEqual(report["shortest_trap_path"], [["start", "take", "a"]])
        self.assertFalse(report["unreachable_goals"])

    def test_same_room_different_inventory_and_recovery(self):
        report = self.run_graph("start,enter,room\nroom,back,start\nroom,take,room_key\n"
                                "room_key,unlock,end\nunused,enter,unused\n", "end")
        self.assertEqual(report["reachable"], 4)
        self.assertFalse(report["traps"])

    def test_start_is_trapped(self):
        report = self.run_graph("start,wait,start\nelsewhere,win,end\n", "end", code=1)
        self.assertEqual(report["traps"], ["start"])
        self.assertEqual(report["shortest_trap_path"], [])
        self.assertEqual(report["unreachable_goals"], ["end"])

    def test_terminal_ends_exploration(self):
        report = self.run_graph("start,accept,yes\nyes,change,no\n", "yes", "no", code=1)
        self.assertEqual(report["unreachable_goals"], ["no"])
        self.assertFalse(report["traps"])

    def test_invalid_graph_or_label(self):
        for rows in ("start, ,end\n", "start,go\n", "start,go,other\n", "entry,go,end\n"):
            with self.subTest(rows=rows):
                self.run_graph(rows, "end", code=2)


if __name__ == "__main__":
    unittest.main()
