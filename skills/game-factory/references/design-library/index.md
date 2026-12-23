# Design library

Short building blocks for design problems, for any genre and engine. Find your problem below and read the two to five blocks that fit, not the whole library. A small, clear task (one value, one fault, one detail) needs none. The game decides which elements it needs: leave out what the concept does without. Before handing over a plan, recalculate it: distance divided by speed for every reaction and walk, jumps with a margin, text against sketch. A passed check does not prove that the result is fun.

## Shape of a space

- [Connection map](connection-map.md): a level, arena or map plays as one path, or its forks and shortcuts change nothing.
- [Returning to a place](returning-to-a-place.md): an area is used again and must mean something new.
- [Space without ground](open-space.md): flight or space; players lose up, down and the goal, or are hit from nowhere.
- [Long trips](long-trips.md): travel across a large world is empty or feels like a corridor.
- [View, controls and scale](view-and-scale.md): sizes must fit what the camera shows and how fast the player can turn or stop.

## Moving

- [Racing lines and passing places](racing-line.md): a track is unrelated corners, nobody passes, one error ends the race.
- [Movement chains](move-chains.md): jumps and dashes work alone, but a run stops and starts.

## Fights

- [Fight positions](fight-positions.md): the player finds one good spot, or the doorway, and stays.
- [Range and sight](range-and-sight.md): weapons, units or enemies differ on paper but not in the space.
- [Reach, timing and edges](reach-and-edges.md): one close attack beats everything, or a wall or ledge traps.

## Playing together or against each other

- [Spawn fairness](spawn-fairness.md): players die on arrival or are waited for.
- [Contested places and item timing](contested-places.md): pickups or strong positions are ignored or decide the match.
- [Shared tasks and roles](shared-tasks.md): partners play alone side by side, or one waits.

## Exploring without fights

- [Open leads](open-leads.md): free order, progress through what the player finds out.
- [Routines to learn](routines.md): people or events follow a timetable that the player can learn and use.

## Characters the game controls

Enemies, companions, inhabitants and computer opponents. A game without them (a falling-block puzzle, for example) needs none of this. To build them: the stored guides `third_party/awesome-gamedev-agent-skills/skills/disciplines/game-ai/SKILL.md` (model, senses, paths) and `third_party/awesome-gamedev-agent-skills/skills/disciplines/ai-behavior-trees-utility-ai/SKILL.md` (trees, scores), after their [rules](../tools.md#stored-outside-guides); faults: [Explain a pursuit](../agents-and-saves.md#explain-a-pursuit). A language model as a character's brain is a separate subject with its own cost, delay and safety questions.

- [Simplest model that looks clever](simplest-model.md): characters or enemies feel stupid, or a bigger decision system is tempting.
- [Readable intention](readable-intention.md): attacks or moves come out of nowhere and feel unfair.
- [Taking turns in a group](taking-turns.md): a group strikes all at once, or waits politely.
- [Alarm and calm again](alarm-levels.md): characters flip between blind and all-knowing.
- [Companions that help](companions.md): the companion is annoying, in the way or useless.
- [Inhabitants who remember](remembering-people.md): people ignore what the player did.
- [Computer opponent](computer-opponent.md): the opponent in a strategy, card or racing game plays aimlessly or seems to cheat.

## Progress over hours

What makes the next hour different. A short or purely skill-based game may need none of this group or the next.

- [Goals near and far](goal-horizons.md): the middle drags, or there is no reason to go on.
- [Unlocks that open decisions](unlocks.md): new things feel like bigger numbers, or stay unused.
- [Power against challenge](power-curve.md): late fights turn trivial or into a slog.
- [Currency that gets spent](currency-sinks.md): nobody spends the currency, or nothing is affordable.

## Starting, failing and playing again

- [The first minutes](first-minutes.md): newcomers read, wait or leave before playing.
- [Getting going again](after-failure.md): failure repeats known stretches, spirals or means nothing.
- [What a run leaves behind](between-runs.md): runs blur, or carried strength replaces skill.
- [A reason to play again](replay.md): nothing is left after one time through.

## Genre cards

Only for a whole game or a mixture of genres: what carries the genre, which blocks come first, a cheap first test. A single task skips them.

- [Shooter](genres/shooter.md)
- [Action adventure and stealth](genres/action-adventure-stealth.md)
- [Platformer](genres/platformer.md)
- [Fighting and brawler](genres/fighting-brawler.md)
- [Racing and driving](genres/racing-driving.md)
- [Flight and space](genres/flight-space.md)
- [Sports and physics](genres/sports-physics.md)
- [Role-playing](genres/role-playing.md)
- [Roguelike and run-based](genres/roguelike.md)
- [Survival, crafting and horror](genres/survival-horror.md)
- [Casual, idle and party](genres/casual-party.md)
- [Card and board](genres/card-board.md)
- [Multiplayer, across genres](genres/multiplayer.md): competitive or cooperative play in any genre.

## Covered elsewhere

Read the [rules for stored guides](../tools.md#stored-outside-guides) before using one.

- Movement measurements, blockout, teaching a mechanic, gating and soft locks, guidance and landmarks, tension curve: the stored guide `third_party/awesome-gamedev-agent-skills/skills/disciplines/level-design/SKILL.md`.
- Jump feel, forgiveness windows, gap sizes, wall jumps: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/platformer/SKILL.md`.
- Shot model, time to kill, recoil, spread: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/fps-shooter/SKILL.md`.
- Fixed step, jitter, objects passing through walls: the stored guide `third_party/awesome-gamedev-agent-skills/skills/disciplines/physics-tuning/SKILL.md`.
- Character stats, damage formulas, level curves, loot and quests: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/rpg/SKILL.md`.
- Run seeds, floor checks, turn order, field of view, run and profile saves: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/roguelike/SKILL.md`.
- Needs, recipes, spoilage, building and raid pacing: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/survival-crafting/SKILL.md`.
- Card zones, effect order, shuffling and deck odds: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/card-game/SKILL.md`.
- Sight lines, return paths, empty areas, time between decisions: [Level design](../design.md#level-design).
- Telegraphs, escape options, breathers, spawn tables and reset rules: [Encounter design](../design.md#encounter-design).
- Lag, prediction and reconnect: [Network and multiplayer](../network.md).
- Generated routes, progression across sessions, economy: [Procedural levels, progression and economies](../progression.md).
- Believable places: [World and graphics](../../../game-improve/references/world.md). Difficulty: [Difficulty modes and fairness](../../../game-improve/references/balance.md).
