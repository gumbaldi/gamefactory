"""Exercise the timing summary CLI using disposable, synthetic data."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/summarize_timings.py"


class TimingTests(unittest.TestCase):
    def invoke(self, contents, *options, valid=True):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "samples.csv"
            path.write_text(contents, encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), str(path), *options],
                                    text=True, capture_output=True)
        if valid:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertFalse(result.stdout)

    def test_runs_and_metrics_are_independent(self):
        data = "run,metric,ms\nA,frame,10\nA,tick,2\nB,frame,9\nA,frame,12\n"
        a, tick, b = self.invoke(data, "--budget", "frame=10")
        self.assertEqual((a["n"], a["over_budget"], a["median_ms"]), (2, 1, 11))
        self.assertNotIn("over_budget", tick)
        self.assertEqual((b["n"], b["over_budget"], b["max_ms"]), (1, 0, 9))

    def test_nearest_rank_on_unsorted_samples(self):
        data = "run,metric,ms\n" + "".join(f'A,frame,{i}\n' for i in range(100, 0, -1))
        row, = self.invoke(data)
        self.assertEqual((row["median_ms"], row["p95_ms"], row["p99_ms"]), (50.5, 95, 99))

    def test_bad_data(self):
        self.invoke("run,metric,seconds\nA,tick,1\n", valid=False)
        for sample in ("", "A,tick,-1", "A,tick,NaN", "A,tick,inf", "A,tick", ",tick,12", "A,,1"):
            with self.subTest(sample=sample):
                self.invoke("run,metric,ms\n" + sample, valid=False)

    def test_bad_budgets(self):
        for budget in ("tick=nan", "tick=0", "frame=5", "tick=-4", "tick"):
            with self.subTest(budget=budget):
                self.invoke("run,metric,ms\nA,tick,1\n", "--budget", budget, valid=False)
        self.invoke("run,metric,ms\nA,tick,1\n", "--budget", "tick=3", "--budget", "tick=5", valid=False)


if __name__ == "__main__":
    unittest.main()
