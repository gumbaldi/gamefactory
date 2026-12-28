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

    def test_what_every_session_reads_stays_short(self):
        """Only these pages have a limit. Detail for special occasions goes to pages read on demand."""
        words = {name: len((SKILL / (name + ".md")).read_text(encoding="utf-8").split())
                 for name in ("SKILL", "WORKFLOW", "QUEUE")}
        self.assertLess(words["SKILL"], 1300, words)
        self.assertLess(sum(words.values()), 3200, words)

    def test_the_director_finds_every_discipline_from_the_entry_page(self):
        roles = SKILL / "references/roles.md"
        linked = {anchor for _, _, path, anchor in local_links(SKILL / "SKILL.md") if path == roles}
        for role in ("game-design", "level-design", "story", "art", "uiux", "audio", "programming",
                     "testing-and-analysis"):
            self.assertIn(role, linked)

    def test_the_course_of_a_project_is_on_the_entry_page(self):
        """Goals and budget, rough plan, rough build, sections, and asking the user whether it is still on course."""
        course = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("## Build, play, improve")[1].split("\n## ")[0]
        steps = ["concept.md#the-start-check", "team.md#can-this-project-fit-the-budget", "concept.md#vision",
                 "production.md#plan-the-game-in-play-order", "production.md#build-one-section",
                 "player-feedback.md#from-remarks-to-direction", "concept.md#compare-with-the-promises",
                 "concept.md#course-check-with-the-user"]
        places = [course.find(step) for step in steps]
        self.assertNotIn(-1, places)
        self.assertEqual(places, sorted(places))

    def test_single_pieces_are_not_put_before_the_user(self):
        """The user judges larger stretches in play. Guides that make pieces must not ask for approval of each."""
        rule = (SKILL / "references/player-feedback.md", "what-reaches-the-user")
        pages = [SKILL / "SKILL.md", SKILL.parent / "game-voice-production/SKILL.md",
                 *(SKILL / "references" / (n + ".md") for n in ("concept", "reference-art"))]
        for page in pages:
            with self.subTest(page=page.name):
                self.assertIn(rule, {(path, anchor) for _, _, path, anchor in local_links(page)})

    def test_fixed_limits_are_on_the_entry_page(self):
        limits = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("## Fixed limits")[1]
        for rule in ("80% used in 5 hours", "97% used in 7 days", "only with consent", "only with permission",
                     "Never commit secrets", "Never claim a test"):
            self.assertIn(rule, limits)

    def test_the_building_order_depends_on_the_game(self):
        text = (SKILL / "references/production.md").read_text(encoding="utf-8")
        for kind in ("puzzle", "racing", "strategy", "campaign", "online", "words or choices"):
            self.assertIn(kind, text)

    def test_subscription_pause_is_reachable_before_work_and_delegation(self):
        for name in ("SKILL", "references/team", "references/studio"):
            with self.subTest(page=name):
                links = {(path, anchor) for _, _, path, anchor in local_links(SKILL / (name + ".md"))}
                self.assertIn((SKILL / "WORKFLOW.md", "subscription-limits"), links)

    def test_project_budget_and_exploration_have_direct_routes(self):
        budget = (SKILL / "references/team.md", "project-budget")
        explore = (SKILL / "references/design.md", "explore-player-actions")
        for name, targets in (("SKILL", {budget, explore}),
                              ("references/concept", {budget, explore}),
                              ("references/roles", {explore}), ("references/design", {budget})):
            with self.subTest(page=name):
                links = {(path, anchor) for _, _, path, anchor in local_links(SKILL / (name + ".md"))}
                self.assertFalse(targets - links, targets - links)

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
