# Movement chains

**Problem:** Each move works alone, but a run through the level stops and starts.

**Use when:** Jump, dash, wall, swing or grind should link. Not for deliberate one-move-at-a-time puzzles.

**How:**

1. For each move note the state it ends in: speed, height, air options left, when the next input counts.
2. Mark which move can follow which.

| After \ next | Jump | Dash | Wall |
|---|---|---|---|

3. Write each passage as its inputs in order, such as run, jump, dash, wall jump.
4. Separate passages with a safe spot where nothing must be pressed.
5. Lengthen chains only after each link has appeared alone.

**Check in play:** Run each passage without pausing. Fail if a link forces an unplanned stop, a required input window is tighter than what testers hit with practice, or one miss repeats more than that passage.

**Fails when:** Every passage allows only one input order although free movement is the appeal.

**Source:** [Smith, Cha and Whitehead, A Framework for Analysis of 2D Platformer Levels](https://expressiveintelligence.github.io/papers/smith-sandbox-08.pdf) (rhythm groups of player actions, rest between them; 2008), read 2026-12-23. Matrix and test: own reasoning, untested.
