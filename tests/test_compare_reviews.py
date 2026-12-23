"""Exercise the review comparison CLI and the example record with invented data."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/game-critic"
SCRIPT = SKILL / "scripts/compare.py"


def record(build="demo-a", goal="Quick choices", **scores):
    return {
        "build": build,
        "profile": {"game": "Tile Trial", "goal": goal, "environment": "Desktop A",
                    "categories": {name: {"test": "Replay R7", "target": "Preview visible"} for name in scores}},
        "findings": {name: {"score": score, "evidence": f"{build} saw {name}"} for name, score in scores.items()},
    }


class CompareReviews(unittest.TestCase):
    def invoke(self, *records, code=0):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for number, data in enumerate(records):
                path = Path(folder) / f"{number}.json"
                path.write_text(json.dumps(data), encoding="utf-8")
                paths.append(str(path))
            result = subprocess.run([sys.executable, "-B", str(SCRIPT), *paths],
                                    text=True, encoding="utf-8", capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertFalse(result.stdout)
            return result.stderr
        return result.stdout

    def test_whole_scale_and_open(self):
        output = self.invoke(record(Low=0, High=10, Unseen=None))
        for line in ("Low · 0 demo-a saw Low", "High · 10 demo-a saw High", "Unseen · open demo-a saw Unseen"):
            self.assertIn(line, output)

    def test_scores_off_the_scale(self):
        for score in (11, -1, 7.5, 7.0, "7", True):
            with self.subTest(score=score):
                self.assertIn("Sound requires an integer from 0 to 10 or null",
                              self.invoke(record(Sound=score), code=2))

    def test_trend_per_category(self):
        output = self.invoke(record(Up=4, Down=10, Same=7, Opened=None, Closed=0),
                             record("demo-b", Up=9, Down=0, Same=7, Opened=5, Closed=None))
        self.assertIn("demo-a → demo-b", output)
        for name, trend, old, new in (("Up", "increased", 4, 9), ("Down", "decreased", 10, 0),
                                      ("Same", "unchanged", 7, 7), ("Opened", "no comparison", "open", 5),
                                      ("Closed", "no comparison", 0, "open")):
            with self.subTest(name):
                self.assertIn(f"{name} · {trend} · previous {old} demo-a saw {name}\n"
                              f"{name} · {new} demo-b saw {name}\n", output)

    def test_different_profiles(self):
        for other in (record("demo-b", goal="Calm play", Sound=7), record("demo-b", Sounds=7)):
            with self.subTest(other=other["profile"]):
                self.assertIn("Profiles differ", self.invoke(record(Sound=7), other, code=2))

    def test_documented_example_is_valid(self):
        page = (SKILL / "references/benchmark.md").read_text(encoding="utf-8")
        example, = re.findall(r"```json\n(.*?)```", page, flags=re.S)
        self.assertIn("Readability · 3", self.invoke(json.loads(example)))


if __name__ == "__main__":
    unittest.main()
