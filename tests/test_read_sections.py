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

    def test_revoked_permission_cannot_survive_as_an_extra_line(self):
        self.page.write_text("# Plan\n## Release\nCheck it.\nMay publish.\n## Test\nLocal.\n")
        ref = "plan.md#release"
        old = self.call(ref, "plan.md#test")
        self.page.write_text(self.page.read_text().replace("May publish.\n", ""))
        current = self.call(ref, "plan.md#test")
        self.call(ref, data=current)
        for stale in (old, old + current, current + old):
            self.call(ref, data=stale, code=1)

    def test_numbered_heading_does_not_hide_a_different_instruction(self):
        self.page.write_text("# Release\nFirst.\n# Release\nSecond.\n# Release-1\nLatest.\n")
        self.assertIn("Latest.", self.call("plan.md#release-1-1"))
        self.page.write_text("# Release\nFirst.\n# Release-1\nSecond.\n# Release\nLatest.\n")
        self.assertIn("Latest.", self.call("plan.md#release-2"))

    def read_skill_section(self, ref):
        return subprocess.check_output(
            [sys.executable, "-B", str(READER), "--root", str(READER.parents[1]), ref],
            encoding="utf-8")

    def test_role_tool_links_deliver_instructions(self):
        import re
        root = READER.parents[1]
        text = (root / "references/roles.md").read_text(encoding="utf-8")
        refs = re.findall(r"\((tools\.md#[^)]+)\)", text)
        self.assertTrue(refs)
        for ref in refs:
            with self.subTest(ref=ref):
                section = self.read_skill_section("references/" + ref)
                self.assertTrue(any(line.strip() for line in section.splitlines()[2:]))

    def test_ui_and_story_reach_the_same_language_guides(self):
        self.assertIn("story.md#edit-player-text", self.read_skill_section("references/roles.md#uiux"))
        self.assertIn("#edit-player-text", self.read_skill_section("references/story.md#write-the-words"))
        edit = self.read_skill_section("references/story.md#edit-player-text")
        self.assertIn("Required for all new or revised text players see or hear, including short UI labels", edit)
        for guide in ("marmbiz/humanizer-de", "blader/humanizer"):
            self.assertIn(guide, edit)

    def test_blind_review_preserves_the_full_assignment_and_story_followup(self):
        skill = (READER.parents[1] / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("independent-check.md#assignment-for-the-checker", skill)
        self.assertNotIn("Ask only “What do you notice?”", skill)
        assignment = self.read_skill_section("references/independent-check.md#assignment-for-the-checker")
        self.assertIn("story-check.md#2-read-it-blind", assignment)
        story = self.read_skill_section("references/story-check.md#2-read-it-blind")
        for question in ("What do I want now, and why?", "Who is against me, and why?",
                         "What do I believe has happened?", "What confuses me?"):
            self.assertIn(question, story)

    def test_specialist_return_covers_decisions_and_source_application(self):
        roles = self.read_skill_section("references/roles.md#roles-and-their-pages")
        self.assertIn("each applicable section", roles)
        self.assertIn("missing or unnecessary inputs", roles)
        self.assertIn("own decisions", self.read_skill_section("references/team.md#rules-for-everyone"))

    def test_fixed_sessions_keep_task_specific_checks(self):
        team = self.read_skill_section("references/studio.md#standing-teams")
        self.assertIn("team.md#choose-model-and-effort", team)
        self.assertIn("scale by the kind of work", team)
        guidance = self.read_skill_section("references/team.md#choose-model-and-effort")
        for rule in ("strongest class at medium effort for the Game Director",
                     "middle class at medium effort for general-purpose workers",
                     "hardest decision still open", "If a required level cannot be met"):
            self.assertIn(rule, guidance)

    def test_task_defaults_survive_scoped_assignment_reads(self):
        guidance = self.read_skill_section("references/team.md#choose-model-and-effort")
        rows = [line.strip("| ").split(" | ") for line in guidance.splitlines()
                if line.startswith("| ")]
        for task, model, effort in (
            ("routine checks", "middle", "low"),
            ("isolated code change", "middle", "low"),
            ("routine programming", "middle", "medium"),
            ("visual comparison", "middle with the needed skills", "medium"),
            ("local level design", "strongest", "low"),
            ("complex enemy AI", "strongest", "low"),
            ("multiplayer synchronization", "strongest", "medium"),
            ("engine architecture", "strongest", "medium"),
        ):
            with self.subTest(task=task):
                matches = [(m, e) for label, m, e in rows if task.lower() in label.lower()]
                self.assertEqual(matches, [(model, effort)])

    def test_continuation_is_reachable_at_package_boundaries(self):
        for ref in ("WORKFLOW.md#work-in-packages", "references/acceptance.md#close-a-package",
                    "SKILL.md#before-handover"):
            with self.subTest(ref=ref):
                self.assertIn("#continue-across-packages", self.read_skill_section(ref))
        rule = self.read_skill_section("SKILL.md#continue-across-packages")
        for target in ("QUEUE.md#before-choosing-work", "references/studio.md#coordinate",
                       "WORKFLOW.md#subscription-limits"):
            self.assertIn(target, rule)

    def test_scoped_reading_keeps_the_stopping_rule_and_its_safeguards(self):
        classify = "QUEUE.md#decide-what-blocks-acceptance"
        finish = "QUEUE.md#finish-the-review"
        self.assertIn(classify, self.read_skill_section("SKILL.md#before-handover"))
        for ref in ("WORKFLOW.md#work-in-packages", "references/acceptance.md#close-a-package"):
            self.assertIn(finish, self.read_skill_section(ref))
        decision = self.read_skill_section(classify)
        self.assertIn("a failed or missing required check", decision)
        self.assertIn("It may remain open at acceptance", decision)
        self.assertIn("update the same ID", decision)
        final = self.read_skill_section(finish)
        self.assertIn("#decide-what-blocks-acceptance", final)
        self.assertIn("two-failed-corrections", final)
        self.assertIn("no blocker remains", final)
        self.assertIn("Skip another general search", final)

    def test_standing_team_keeps_acceptance_and_resource_boundaries(self):
        modes = self.read_skill_section("references/studio.md#coordinate")
        self.assertIn("#standing-teams", modes)
        self.assertIn("independent checkers separate", modes)
        team = self.read_skill_section("references/studio.md#standing-teams")
        self.assertIn("next eligible independent package", team)
        self.assertIn("Reassign only active workers", team)
        self.assertIn("Never build on an unchecked return", team)
        self.assertIn("RECORDS.md#shared-test-slots", team)
        self.assertIn("Never reclaim a slot based on silence",
                      self.read_skill_section("RECORDS.md#shared-test-slots"))

    def test_production_protects_delivery_and_required_checks(self):
        priorities = self.read_skill_section("WORKFLOW.md#production-priorities")
        for rule in ("Fix broken play", "Protect mandatory checks", "within permission",
                     "Never create work to fill a share", "leave workers idle"):
            self.assertIn(rule, priorities)
        progress = self.read_skill_section("WORKFLOW.md#progress-and-cost")
        for rule in ("#production-priorities", "an isolated sample, an integrated change",
                     "stop optional work and shrink the team", "cannot price a task"):
            self.assertIn(rule, progress)

    def test_cosmetic_work_waits_for_the_whole_game_across_scoped_reads(self):
        for ref in ("SKILL.md#continue-across-packages", "WORKFLOW.md#production-priorities",
                    "QUEUE.md#priority-in-play", "references/production.md#build-one-section",
                    "references/team.md#rules-for-everyone",
                    "references/independent-check.md#severe-faults"):
            with self.subTest(ref=ref):
                section = self.read_skill_section(ref).lower()
                self.assertIn("cosmetic", section)
                self.assertIn("final pass", section)
        priorities = self.read_skill_section("WORKFLOW.md#production-priorities")
        self.assertIn("all planned content and features", priorities)
        self.assertIn("playable end to end", priorities)
        self.assertIn("before release checks", priorities)
        self.assertNotIn("next pass on that area", priorities)
        self.assertIn("only exit", self.read_skill_section("QUEUE.md#priority-in-play"))

    def test_scene_rounds_and_bundled_verification_preserve_blockers(self):
        finish = self.read_skill_section("QUEUE.md#finish-the-review")
        for rule in ("two correction rounds", "same playable moment", "new IDs",
                     "keep blockers open", "two-failed-corrections"):
            self.assertIn(rule, finish)
        package = self.read_skill_section("WORKFLOW.md#work-in-packages")
        for rule in ("each failure and protected case", "their interaction",
                     "integrated package", "required reruns"):
            self.assertIn(rule, package)
        check = self.read_skill_section("references/testing.md#godot")
        self.assertIn("WORKFLOW.md#work-in-packages", check)

    def test_campaign_order_survives_planning_assignment_and_takeover(self):
        for ref in ("SKILL.md#continue-across-packages", "WORKFLOW.md#production-priorities",
                    "references/concept.md#roadmap", "references/production.md#plan-the-game-in-play-order",
                    "references/studio.md#standing-teams", "QUEUE.md#before-choosing-work"):
            with self.subTest(ref=ref):
                section = self.read_skill_section(ref).lower()
                self.assertIn("shared development build", section)
                self.assertNotIn("before building the rest section by section", section)
        route = self.read_skill_section("references/production.md#plan-the-game-in-play-order")
        for rule in ("reuse existing assets", "every required route", "before series production",
                     "final balance", "explicit"):
            self.assertIn(rule, route.lower())
        section = self.read_skill_section("references/production.md#build-one-section")
        self.assertIn("next section", section)
        self.assertIn("independent", section)
        self.assertNotIn("Once it works, integrate the required art", section)

    def test_progress_requires_a_connected_route_and_distinct_play_time(self):
        progress = self.read_skill_section("WORKFLOW.md#progress-and-cost").lower()
        for rule in ("newly connected", "playable minutes", "retries", "reused",
                     "unknown", "first gap"):
            self.assertIn(rule, progress)
        acceptance = self.read_skill_section("references/acceptance.md#close-a-package")
        for rule in ("normal entry", "state", "first decision", "isolated"):
            self.assertIn(rule, acceptance.lower())

    def test_decisive_instructions_survive_section_selection(self):
        # These omissions previously passed the link and delivery checks.
        cases = [
            ("references/documentation.md#check-specialist-knowledge", "Verify a delegated claim at its source"),
            ("references/design.md#scenes-along-a-route", "every route to the goal, the shortest first"),
            ("QUEUE.md#when-attention-shifts", "before the next dependent action"),
            ("references/reference-art.md#choose-the-path", "project's required sources and build method first"),
        ]
        for ref, instruction in cases:
            with self.subTest(ref=ref):
                self.assertIn(instruction, self.read_skill_section(ref))

    def test_invalid_or_outside_root_is_not_delivered(self):
        outside = self.root.parent / "other.md"
        outside.write_text("# Private\nOther data\n")
        (self.root / "link.md").symlink_to(outside)
        for ref in ("../other.md#private", "link.md#private", "plan.md", "unknown.md#deposit"):
            with self.subTest(ref=ref):
                self.call(self.refs[0], ref, code=2)
