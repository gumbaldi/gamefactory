# Readable intention

**Problem:** A character acts out of nowhere; the player cannot tell when to answer.

**Use when:** An action asks for an answer: strike, charge, block, call for help. Not for background movement.

**How:** One row per action.

| Action | Announced by | Commits: what stays fixed | Recovers: open to what | Player's answer |
|---|---|---|---|---|

- Announce in pose and sound long enough to answer with this camera and input. Measure it.
- After the commit, stop tracking, or stepping aside does nothing.
- Different answers need different silhouettes and sounds.
- Recovery lasts long enough for a punish to reach.
- *Player sees:* the wind-up, the miss, the opening.

**Check in play:** On paper, fail if a warning is shorter than measured reaction plus the answer, or recovery shorter than approach plus strike. In play, ask after a hit what warned; no answer fails. Repeat muted and from off screen.

**Fails when:** All is slow and loud, so nothing presses, or a feint comes before the honest version is learned.

**Source:** [Damian Isla, Halo 2 AI](https://www.gamedeveloper.com/programming/gdc-2005-proceeding-handling-complexity-in-the-i-halo-2-i-ai) (observers can guess and predict), read 2026-12-23. The rest: own reasoning, untested.
