"""Exercise the worker launch boundary without starting paid workers."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
SCRIPT = SKILLS / "game-factory/scripts/check_launch.py"


class LaunchTests(unittest.TestCase):
    def test_subscription_windows_are_independent_and_inclusive(self):
        settings = {"model": "middle", "effort": "medium"}
        cases = [
            ({"5h": 79.99}, 0), ({"7d": 96.99}, 0),
            ({"5h": 80}, 1), ({"7d": 97}, 1),
            ({"7d": 25, "5h": 80}, 1), ({"5h": 0, "7d": 97}, 1),
            ({"5h": 100, "7d": 99}, 1),
            ({"5h": 0, "7d": None}, 2),
            ({"5h": 0, "7d": 0}, 0),
            ({"5d": 75}, 2), ({"7d": True}, 2), ({"5h": -1}, 2),
            ({"7d": 101}, 2), ({"5h": "80"}, 2), ({}, 2), (None, 2),
        ]
        for usage, expected in cases:
            with self.subTest(usage=usage):
                result = subprocess.run(
                    [sys.executable, str(SCRIPT)], capture_output=True, text=True,
                    input=json.dumps({"plan": settings, "request": settings, "usage": usage}))
                self.assertEqual(result.returncode, expected, result.stderr)
                if expected == 1:
                    for window, percent in usage.items():
                        if percent >= {"5h": 80, "7d": 97}[window]:
                            self.assertIn(window, result.stderr)

    def test_launch(self):
        plan = {"model": "middle", "effort": "medium"}
        for request, expected in [
            ({"name": "worker", "message": "Use middle at medium effort"}, 1),
            ({"model": "middle"}, 1),
            ({"effort": "medium"}, 1),
            (dict(plan, effort="low"), 1),
            (dict(plan, model="strongest"), 1),
            (plan, 0),
            (None, 2),
        ]:
            with self.subTest(request=request):
                result = subprocess.run(
                    [sys.executable, str(SCRIPT)], capture_output=True, text=True,
                    input=json.dumps({"plan": plan, "request": request}))
                self.assertEqual(result.returncode, expected, result.stderr)

    def test_only_the_approved_plan_can_explain_a_restricted_control(self):
        plan = {"model": "middle", "unavailable": {"effort": "fixed by environment"}}
        cases = [
            (plan, {"model": "middle"}, 0),
            (plan, plan, 2),
            (plan, {"model": "middle", "unavailable": {"effort": "different"}}, 2),
            (plan, {"model": "strongest"}, 1),
            (plan, {"model": "middle", "effort": "high"}, 1),
            ({"effort": "low", "unavailable": {"model": "inherited"}}, {"effort": "low"}, 0),
            ({"model": "middle"}, plan, 2),
            (dict(plan, effort="high"), {}, 2),
            ({"unavailable": {"model": "locked", "effort": "fixed"}}, {}, 2),
            (dict(plan, unavailable={"effort": " "}), {}, 2),
            (dict(plan, unavailable={"effort": "locked", "other": "locked"}), {}, 2),
        ]
        for planned, request, expected in cases:
            with self.subTest(planned=planned, request=request):
                result = subprocess.run(
                    [sys.executable, str(SCRIPT)], capture_output=True, text=True,
                    input=json.dumps({"plan": planned, "request": request}))
                self.assertEqual(result.returncode, expected, result.stderr)
