"""Regression cases for reconciling playable builds without a game dependency."""
from copy import deepcopy
import json
from pathlib import Path
import random
import subprocess
import sys
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/game-factory"
sys.path.insert(0, str(SKILL / "scripts"))
import check_coverage  # noqa: E402


def complete():
    expected = {
        "guide/winter": {"owner": "art", "checks": {
            "shape": "view", "surface": "view", "walk": "play", "greeting": "listen"}},
        "guide/summer": {"owner": "art", "checks": {"shape": "view", "surface": "view"}},
        "tool/pump/prime": {"owner": "tools", "checks": {"grip": "view", "cycle": "play"}},
        "tool/pump/empty": {"owner": "tools", "checks": {"response": "play"}},
        "lamp/east/lit": {"owner": "stage", "checks": {"placement": "view"}},
        "lamp/west/lit": {"owner": "stage", "checks": {"placement": "view"}},
        "gate/label/line2": {"owner": "stage", "checks": {"bounds": "test", "read": "play"}},
    }
    reviews = [dict(id=uid, check=check, method=method, build="b2", reviewer="reader",
                    result="passed", evidence=f"route at {index}s, {uid} {check}")
               for index, (uid, item) in enumerate(expected.items())
               for check, method in item["checks"].items()]
    return dict(build="b2", expected=expected, observed_build="b2",
                observed=list(expected), reviews=reviews)


class CoverageTests(unittest.TestCase):
    def run_cli(self, raw, code):
        result = subprocess.run([sys.executable, str(SKILL / "scripts/check_coverage.py")],
                                text=True, input=raw, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        if code == 2:
            self.assertTrue(result.stderr)
            self.assertFalse(result.stdout)
        else:
            self.assertFalse(result.stderr)
        return result.stdout

    def test_documented_example_needs_second_placement(self):
        raw = (SKILL / "RECORDS.md").read_text().split("```json\n")[1].split("```")[0]
        self.assertEqual(self.run_cli(raw, 1), "clock/west/dusk / read: no review\n")

    def test_full_returns_may_share_footage_and_arrive_out_of_order(self):
        data = complete()
        data["reviews"].reverse()
        data["observed"].reverse()
        self.assertEqual(self.run_cli(json.dumps(data), 0), "")

    def test_large_reports_are_bounded_without_hiding_failure(self):
        data = complete()
        data["reviews"] = []
        raw = json.dumps(data)
        short = self.run_cli(raw, 1)
        self.assertEqual(len(short.splitlines()), 6)
        total = len(check_coverage.compare(data))
        self.assertIn(f"{total} gaps in total", short)
        full = subprocess.run([sys.executable, str(SKILL / "scripts/check_coverage.py"), "--all"],
                              input=raw, capture_output=True, text=True)
        self.assertEqual(full.returncode, 1)
        self.assertEqual(full.stdout.splitlines(), check_coverage.compare(data))

    def test_equal_counts_hide_a_missing_action_and_an_extra_state(self):
        data = complete()
        data["observed"][2] = "tool/pump/burst"
        self.assertCountEqual(check_coverage.compare(data),
                              ["tool/pump/prime: unseen", "tool/pump/burst: unplanned"])

    def test_inventory_and_scene_snapshot_without_returns_prove_no_checks(self):
        data = complete()
        count = len(data["reviews"])
        data["reviews"] = []
        self.assertEqual(len(check_coverage.compare(data)), count)
        data["observed"] = []
        self.assertEqual(len(check_coverage.compare(data)), count + len(data["expected"]))

    def test_every_check_is_indispensable_even_when_related_checks_pass(self):
        for index, row in enumerate(complete()["reviews"]):
            with self.subTest(row=row):
                data = complete()
                data["reviews"].pop(index)
                self.assertEqual(check_coverage.compare(data),
                                 [f"{row['id']} / {row['check']}: no review"])

    def test_wrong_kind_of_evidence(self):
        for check, substitute in [("cycle", "view"), ("read", "test"), ("greeting", "play")]:
            with self.subTest(check=check):
                data = complete()
                row = next(r for r in data["reviews"] if r["check"] == check)
                wanted, row["method"] = row["method"], substitute
                self.assertEqual(check_coverage.compare(data),
                                 [f"{row['id']} / {check}: needs {wanted}"])

    def test_stale_observation_or_review_blocks(self):
        data = complete()
        data["observed_build"] = "b1"
        self.assertEqual(check_coverage.compare(data), ["observations from a different build"])
        data["observed_build"] = "b2"
        data["reviews"][0]["build"] = "b1"
        self.assertEqual(check_coverage.compare(data), ["guide/winter / shape: stale review"])

    def test_failed_open_or_temporary_cannot_pass(self):
        for status in ("failed", "open", "temporary"):
            data = complete()
            data["reviews"][0]["result"] = status
            self.assertEqual(check_coverage.compare(data), [f"guide/winter / shape: {status}"])

    def test_wrong_use_or_check_does_not_replace_missing_review(self):
        for field in ("check", "id"):
            data = complete()
            data["reviews"][0][field] = "scene"
            gaps = check_coverage.compare(data)
            self.assertEqual(len(gaps), 2)
            self.assertIn("unexpected review", gaps[0])
            self.assertIn("guide/winter / shape: no review", gaps)

    def test_reject_duplicate_keys_ids_and_reviews_including_conflicting_verdicts(self):
        raw = json.dumps(complete())
        self.run_cli(raw.replace('"shape": "view"', '"shape": "test", "shape": "view"', 1), 2)
        for key in ("observed", "reviews"):
            data = complete()
            data[key].append(deepcopy(data[key][0]))
            if key == "reviews":
                data[key][0]["result"] = "failed"
            self.run_cli(json.dumps(data), 2)

    def test_reject_bad_inputs_and_vacuous_success(self):
        for raw in ("{", "null", "[]", "{}", '{"build":"b2"}'):
            self.run_cli(raw, 2)
        for key, value in [("expected", {}), ("expected", []), ("observed", "guide"),
                           ("reviews", {}), ("reviews", [None]), ("build", " "),
                           ("observed_build", False), ("observed", [{}])]:
            with self.subTest(key=key):
                data = complete()
                data[key] = value
                with self.assertRaises(ValueError):
                    check_coverage.compare(data)

    def test_incomplete_ownership_checks_or_reviews_are_invalid(self):
        for key, value in [("owner", "TBD"), ("owner", ""), ("checks", {}),
                           ("checks", {"": "test"}), ("checks", {"pose": "auto"})]:
            data = complete()
            data["expected"]["guide/winter"][key] = value
            with self.assertRaises(ValueError):
                check_coverage.compare(data)
        for key in complete()["reviews"][0]:
            for value in (None, " ", "unknown", 42, []):
                data = complete()
                data["reviews"][0][key] = value
                with self.assertRaises(ValueError):
                    check_coverage.compare(data)
        for key in ("result", "method"):
            data = complete()
            data["reviews"][0][key] = "maybe"
            with self.assertRaises(ValueError):
                check_coverage.compare(data)

    def test_changed_observation_and_review_subsets(self):
        rng = random.Random(4809)
        for _ in range(250):
            data = complete()
            missing = set()
            for uid in list(data["observed"]):
                if rng.randrange(3) == 0:
                    data["observed"].remove(uid)
                    missing.add(f"{uid}: unseen")
            for row in list(data["reviews"]):
                if rng.randrange(3) == 0:
                    data["reviews"].remove(row)
                    missing.add(f"{row['id']} / {row['check']}: no review")
            rng.shuffle(data["reviews"])
            self.assertCountEqual(check_coverage.compare(data), missing)


if __name__ == "__main__":
    unittest.main()
