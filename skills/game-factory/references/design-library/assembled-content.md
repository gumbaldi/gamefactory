# Levels, tasks and rewards from parts

**Problem:** Generated content cannot be finished, or all plays alike.

**Use when:** Runs or tasks repeat. Not for a fixed, hand-made campaign. Route dependencies and economy: [procedural levels](../progression.md). Map algorithms: the stored guide `third_party/awesome-gamedev-agent-skills/skills/disciplines/procedural-gen/SKILL.md`, after its [rules](../tools.md#stored-outside-guides). First: [what may adapt](adapting-rules.md).

**How:**

1. Parts state what they need and offer. Tasks and rewards are templates with slots.
2. Build the required path first, then fill around it.
3. List every promise and how it holds.

| Promise | Held by | If it breaks |
|---|---|---|
| Exit reachable | built that way | bug |
| Task target exists | test | draw again |
| Reward is usable | test | next reward |

4. Limit retries; end in a hand-made result.
5. Vary what changes the player's decision, not only looks.

**Check in play:** Over many seeds, any broken promise or frequent fallback fails. Of three results, a player must play some differently.

**Fails when:** Rules so tight that one result remains, or slots that fill into nonsense.

**Source:** [Darius Kazemi on Spelunky](http://tinysubversions.com/spelunkyGen/) (path first; no promise off it); [Smith and others](https://homes.cs.washington.edu/~zoran/answer-set-level-design.pdf) (name guarantees, then enforce them), both read 2026-12-23. Table and check: own reasoning, untested.
