# Placement that matters

**Problem:** Buildings or towers go wherever there is room, or one perfect layout is copied every time.

**Use when:** Players choose where things stand: city, base, factory, colony, tower defense.

**How:** One row per placeable thing.

| Thing | Gains near | Loses near | Shown before placing | Cost to move |
|---|---|---|---|---|

- Let pulls conflict: a bakery that raises income and fire risk around it.
- Let the ground differ: shape, resources, height, paths.
- Show reach and effect while placing.
- Keep early correction cheap, so players try.
- Towers: reach against the path, see [Range and sight](range-and-sight.md).

**Check in play:** Calculate one thing in three reasonable spots: fail if the results are alike. Copy the best layout onto another map: fail if it works unchanged. Ask testers why they chose a spot; "there was room" fails.

**Fails when:** Building is decoration or expression; then free placement is right.

**Source:** [Anno 117 devblog](https://www.anno-union.com/?p=20806) (production buildings give bonuses and penalties to neighbours within a shown radius); [Dorfromantik interview](https://www.gamedeveloper.com/disciplines/sparking-joy-through-tile-placement-in-idyllic-village-builder-i-dorfromantik-i-) (quests gave tile placing a purpose), read 2026-12-23. Table and check: own reasoning, untested.
