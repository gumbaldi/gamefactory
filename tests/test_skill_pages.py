"""Check that the skills hold the knowledge themselves: links resolve and key pages are close."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/game-factory"
sys.path.insert(0, str(SKILL / "scripts"))
import check_docs  # noqa: E402


def local_links(page):
    """Yield (finding, file or folder, anchor) for every relative link of a page."""
    _, body, first = check_docs.split_header(page.read_text(encoding="utf-8"))
    for _, target, _ in check_docs.links(body, first):
        if target and not target.startswith("//") and ":" not in target:
            kind, path, anchor = check_docs.resolve(page, target, ROOT)
            yield target, kind, path, anchor


class SkillPageTests(unittest.TestCase):
    def test_links_and_anchors_resolve_inside_skills(self):
        for page in sorted((ROOT / "skills").rglob("*.md")):
            for target, kind, path, anchor in local_links(page):
                with self.subTest(page=page.relative_to(ROOT).as_posix(), target=target):
                    self.assertIsNone(kind)
                    self.assertIn(ROOT / "skills", path.parents)
                    if anchor and path.suffix == ".md":
                        self.assertIn(anchor, check_docs.anchors(path))

    def test_all_entries_reach_the_same_workflow(self):
        for page in [*SKILL.parent.glob("*/SKILL.md"), SKILL / "references/roles.md"]:
            with self.subTest(page=page):
                self.assertIn(SKILL / "WORKFLOW.md", {path for _, _, path, _ in local_links(page)})

    def test_playable_handoffs_and_complete_reviews_reach_coverage(self):
        acceptance = SKILL / "references/acceptance.md"
        for name in ("SKILL", "WORKFLOW", "references/improve", "references/concept",
                     "references/independent-check", "references/roles"):
            page = SKILL / (name + ".md")
            with self.subTest(page=name):
                links = {(path, anchor) for _, _, path, anchor in local_links(page)}
                self.assertIn((acceptance, "verify-playable-coverage"), links)
                if name in ("SKILL", "WORKFLOW", "references/independent-check"):
                    self.assertIn((acceptance, "plan-the-coverage"), links)
        for name in ("visual-review", "audio-production", "independent-check"):
            page = SKILL / "references" / (name + ".md")
            with self.subTest(page=name):
                self.assertIn((acceptance, "inspect-each-use"),
                              {(path, anchor) for _, _, path, anchor in local_links(page)})

    def test_recovery_and_craft_checks_are_reachable(self):
        for name in ("SKILL", "WORKFLOW", "references/roles"):
            page = SKILL / (name + ".md")
            with self.subTest(page=name):
                links = {(path.name, anchor) for _, _, path, anchor in local_links(page) if path}
                self.assertIn(("QUEUE.md", "before-choosing-work"), links)
                self.assertIn(("design-checks.md", "look-for-blind-spots"), links)
                if name == "SKILL":
                    self.assertIn(("roles.md", "roles-and-their-pages"), links)
                    self.assertIn(("roles.md", "role-boundaries"), links)
                if name != "WORKFLOW":
                    self.assertIn(("testing.md", "verify-an-action"), links)
                else:
                    self.assertIn(("documentation.md", "verify-a-shared-handoff"), links)

    def test_subscription_pause_is_reachable_before_work_and_delegation(self):
        for name in ("SKILL", "references/team", "references/studio"):
            with self.subTest(page=name):
                links = {(path, anchor) for _, _, path, anchor in local_links(SKILL / (name + ".md"))}
                self.assertIn((SKILL / "WORKFLOW.md", "subscription-limits"), links)

    def test_priority_and_cost_checks_are_reachable_at_decision_points(self):
        routes = {
            ("references/studio.md", "coordinate"): ("SKILL",),
            ("references/studio.md", "standing-teams"): (
                "QUEUE", "WORKFLOW", "references/studio", "references/team"),
            ("RECORDS.md", "shared-test-slots"): ("references/studio", "references/team"),
            ("references/testing.md", "build-a-reproducible-case"): (
                "references/studio", "references/testing", "references/playtesting"),
            ("references/acceptance.md", "integrate-and-report"): ("references/studio",),
            ("references/documentation.md", "manage-temporary-files"): (
                "SKILL", "WORKFLOW", "references/roles", "references/studio",
                "../game-critic/SKILL", "../game-voice-production/SKILL"),
            ("references/production.md", "plan-the-game-in-play-order"): (
                "SKILL", "references/concept", "references/improve", "references/roles"),
            ("references/production.md", "build-one-section"): (
                "SKILL", "WORKFLOW", "references/studio", "references/roles", "references/design"),
            ("references/design-checks.md", "look-for-blind-spots"): (
                "SKILL", "references/studio", "references/descriptions", "references/acceptance"),
            ("references/acceptance.md", "judge-the-scene"): (
                "SKILL", "WORKFLOW", "references/independent-check"),
            ("references/testing.md", "verify-an-action"): ("references/acceptance",),
            ("references/audio-production.md", "music-and-effects"): (
                "references/roles", "references/studio", "references/free-tools",
                "references/tools", "references/descriptions"),
            ("references/free-tools.md", "music-and-sound"): ("references/audio-production",),
            ("references/tools.md", "installed-outside-tools"): ("references/audio-production",),
            ("references/team.md", "choose-model-and-effort"): ("SKILL", "WORKFLOW", "references/studio"),
            ("QUEUE.md", "priority-in-play"): ("SKILL", "references/improve", "references/studio"),
            ("WORKFLOW.md", "progress-and-cost"): ("SKILL", "QUEUE", "references/team"),
            ("WORKFLOW.md", "production-priorities"): (
                "SKILL", "QUEUE", "WORKFLOW", "references/team", "references/studio"),
            ("WORKFLOW.md", "work-in-packages"): ("QUEUE", "references/acceptance"),
        }
        for (page, section), callers in routes.items():
            for name in callers:
                with self.subTest(caller=name, section=section):
                    links = {(path, anchor) for _, _, path, anchor in local_links(SKILL / (name + ".md"))}
                    self.assertIn((SKILL / page, section), links)

    def test_project_budget_and_exploration_have_direct_routes(self):
        budget = (SKILL / "references/team.md", "project-budget")
        explore = (SKILL / "references/design.md", "explore-player-actions")
        for name, targets in (("SKILL", {budget, explore}), ("WORKFLOW", {budget}),
                              ("references/concept", {budget, explore}),
                              ("references/roles", {explore}), ("references/design", {budget})):
            with self.subTest(page=name):
                links = {(path, anchor) for _, _, path, anchor in local_links(SKILL / (name + ".md"))}
                self.assertFalse(targets - links, targets - links)

    def test_package_checks_are_reachable_at_assignment_and_acceptance(self):
        for name in ("SKILL", "WORKFLOW", "QUEUE", "references/improve", "references/roles", "references/studio"):
            with self.subTest(page=name):
                page = SKILL / (name + ".md")
                links = {(path.name, anchor) for _, _, path, anchor in local_links(page) if path}
                if name != "QUEUE":
                    self.assertIn(("acceptance.md", "close-a-package"), links)
                if name in ("SKILL", "QUEUE", "references/studio"):
                    self.assertIn(("WORKFLOW.md", "work-in-packages"), links)
        for name in ("SKILL", "references/acceptance"):
            with self.subTest(page=name):
                links = {(path.name, anchor) for _, _, path, anchor in local_links(SKILL / (name + ".md")) if path}
                self.assertIn(("documentation.md", "save-a-recovery-point"), links)
                self.assertIn(("QUEUE.md", "when-attention-shifts"), links)

    def test_key_pages_are_within_two_links(self):
        near, queue = set(), [SKILL / "SKILL.md"]
        for _ in range(2):
            queue = [path for page in queue for _, _, path, _ in local_links(page)
                     if path and path.suffix == ".md"]
            near.update(queue)
        for name in ("engine-choice", "analysis", "free-tools", "style-guide"):
            with self.subTest(name):
                self.assertIn(SKILL / "references" / (name + ".md"), near)

    def test_every_guide_belongs_to_a_role_or_to_the_director(self):
        """A guide that no role names is knowledge nobody uses."""
        director = {"roles", "team", "examples", "concept", "concept-template", "documentation",
                    "knowledge-template", "improve", "studio", "acceptance"}
        roles = SKILL / "references/roles.md"
        named = {path for _, _, path, _ in local_links(roles)}
        for page in sorted((SKILL / "references").glob("*.md")):
            if page.stem not in director:
                with self.subTest(page.stem):
                    self.assertIn(page.resolve(), {path.resolve() for path in named if path})

    def test_roles_lead_to_the_pages_of_their_area(self):
        text = (SKILL / "references/roles.md").read_text(encoding="utf-8")
        sections = {part.split("\n")[0]: part for part in text.split("\n## ")[1:]}
        needed = {
            "Art": ["visual-review.md", "ui-design.md#create-and-check-ui-graphics"],
            "Audio": ["audio-production.md#music-and-effects", "experience.md#voice-direction"],
            "UI/UX": ["visual-review.md", "design-library/view-and-scale.md",
                      "ui-design.md#create-and-check-ui-graphics"],
            "Programming": ["engineering.md#keep-code-maintainable"],
            "Testing and Analysis": ["visual-review.md", "testing.md#mutation-testing",
                                     "art.md#visual-effects", "ui-design.md#design-hud-and-menus",
                                     "production.md#games-user-research", "playtesting.md#stress-and-interpret"],
            "Level Design": ["progression.md#", "long-trips.md", "returning-to-a-place.md",
                             "connection-map.md", "bases-and-chokes.md", "unlocks.md",
                             "power-curve.md", "goal-horizons.md"],
        }
        for role, pages in needed.items():
            for page in pages:
                with self.subTest(role=role, page=page):
                    self.assertIn(page, sections[role])

    def test_descriptions_are_led_to_their_guide(self):
        """Where a description is written or checked, the guide to it is one link away."""
        for name in ("independent-check", "visual", "improve", "reference-art", "audio-production"):
            page = SKILL / "references" / (name + ".md")
            with self.subTest(name):
                self.assertIn("descriptions.md", {path.name for _, _, path, _ in local_links(page) if path})

    def test_role_table_and_role_page_match(self):
        studio = SKILL / "references/studio.md"
        self.assertIn(studio, {path for _, _, path, _ in local_links(SKILL / "SKILL.md")})
        rows = [line for line in studio.read_text(encoding="utf-8").splitlines()
                if line.startswith("| [") and "](roles.md#" in line]
        table = {line.split("](", 1)[0][3:]: line.split("roles.md#", 1)[1].split(")", 1)[0]
                 for line in rows}
        text = (SKILL / "references/roles.md").read_text(encoding="utf-8")
        sections = text.split("\n## ")[1:]
        titles = {section.splitlines()[0] for section in sections}
        self.assertEqual(set(table), titles)
        self.assertEqual(len(rows), len(titles))
        for title, anchor in table.items():
            self.assertEqual(anchor, title.lower().replace("/", "").replace(" ", "-"))
        for section in sections:
            with self.subTest(section.splitlines()[0]):
                self.assertIn("**Always:**", section)

    def test_project_documents_are_english_by_default(self):
        """No page leaves the language of a game's documents open."""
        for page in sorted((ROOT / "skills").rglob("*.md")):
            with self.subTest(page.relative_to(ROOT).as_posix()):
                text = page.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"project's documentation language|in the project's language")
        for name in ("concept", "concept-template", "style-guide", "knowledge-template",
                     "operations-template", "quality-page"):
            with self.subTest(name):
                text = (SKILL / "references" / (name + ".md")).read_text(encoding="utf-8")
                self.assertIn("documentation.md#language", text)


if __name__ == "__main__":
    unittest.main()
