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

## Puzzles, secrets and rhythm

A game needs only what it does: a falling-block puzzle has no clues, chains or traces.

- [Chart of what depends on what](puzzle-chain.md): players get stuck with one thing left to try, or can no longer finish.
- [Fair clues and hints](fair-hints.md): players stuck on a puzzle call the answer unfair or look it up.
- [A puzzle that teaches its rule](rule-lessons.md): rules are explained in text, missed or never combined.
- [A past told by traces](traces.md): tell a place's past without text.
- [The moment a secret comes out](reveal.md): a discovery in a level passes unnoticed.
- [Input on the beat](beat-timing.md): hits in time are judged wrong.
- [A chart that follows the music](beat-chart.md): notes feel random or come without warning.

## Characters the game controls

Enemies, companions, inhabitants and computer opponents. A game without them (a falling-block puzzle, for example) needs none of this. To build them: the stored guides `third_party/awesome-gamedev-agent-skills/skills/disciplines/game-ai/SKILL.md` (model, senses, paths) and `third_party/awesome-gamedev-agent-skills/skills/disciplines/ai-behavior-trees-utility-ai/SKILL.md` (trees, scores), after their [rules](../tools.md#stored-outside-guides); faults: [Explain a pursuit](../agents-and-saves.md#explain-a-pursuit). A language model as a character's brain is a separate subject with its own cost, delay and safety questions.

- [Simplest model that looks clever](simplest-model.md): characters or enemies feel stupid, or a bigger decision system is tempting.
- [Readable intention](readable-intention.md): attacks or moves come out of nowhere and feel unfair.
- [Taking turns in a group](taking-turns.md): a group strikes all at once, or waits politely.
- [Alarm and calm again](alarm-levels.md): characters flip between blind and all-knowing.
- [Companions that help](companions.md): the companion is annoying, in the way or useless.
- [Inhabitants who remember](remembering-people.md): people ignore what the player did.
- [Computer opponent](computer-opponent.md): the opponent in a strategy, card or racing game plays aimlessly or seems to cheat.

## Strategy, towers and building

Strategy, tactics, tower defense, city, factory and management games. A game without an opponent or without failure skips what does not apply.

- [Bases, chokes and open ground](bases-and-chokes.md): a strategy or tactics map where one start is better or one spot decides everything.
- [Scouting and hidden information](scouting.md): players lose to what they could not know, or nothing is hidden.
- [A lead that can still be caught](runaway-lead.md): the first advantage decides, or a settled match drags on.
- [Production chains and bottlenecks](production-chain.md): more of the same solves everything, or a stall has no visible cause.
- [Placement that matters](placement.md): buildings or towers go anywhere, or one layout is always copied.
- [Systems the player can trace](traceable-systems.md): something goes wrong and the player cannot tell why.
- [Crises that can be prepared for](crises.md): a running system gets dull, or disaster comes from nowhere.
- [Decisions as the empire grows](decision-load.md): turns or minutes fill up with chores.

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

## A game that adapts

For games that play differently each time or answer the state of the world and the player's way of playing. Not needed for a competition that must be equal for everyone, a fixed puzzle or a one-time authored sequence.

Read [What may adapt](adapting-rules.md) first (watched values, limits, fallback, log, seed). Then take only what the wish needs:

- "Each run shall feel different": parts, pressure and calm, story pieces.
- "The story shall react to what the player did": story pieces, then groups or inhabitants.
- "Adapt to weaker players": difficulty.

- [Pressure and calm](pressure-and-calm.md): threats or events come at a flat rate, pile up or are learned by heart.
- [Difficulty that adapts](adapting-difficulty.md): weaker players stall and strong ones coast.
- [Story pieces in any order](story-pieces.md): events contradict each other, or nothing fits any more.
- [A world that acts on itself](acting-world.md): the world waits, and every reaction is scripted.
- [Groups that remember](group-memory.md): deeds change nothing between factions.
- [Levels, tasks and rewards from parts](assembled-content.md): generated content is unbeatable or all alike.
- [Offers that fit the player](play-style.md): the game offers what this player does not care for.

## Genre cards

Only for a whole game or a mixture of genres: what carries the genre, which blocks come first, a cheap first test. A single task skips them.

- [Shooter](genres/shooter.md)
- [Action adventure and stealth](genres/action-adventure-stealth.md)
- [Platformer](genres/platformer.md)
- [Fighting and brawler](genres/fighting-brawler.md)
- [Racing and driving](genres/racing-driving.md)
- [Real-time strategy](genres/real-time-strategy.md)
- [Turn-based strategy, 4X and tactics](genres/turn-based-strategy.md)
- [Tower defense](genres/tower-defense.md)
- [City, factory and management](genres/builder-management.md)
- [Flight and space](genres/flight-space.md)
- [Sports and physics](genres/sports-physics.md)
- [Role-playing](genres/role-playing.md)
- [Roguelike and run-based](genres/roguelike.md)
- [Survival, crafting and horror](genres/survival-horror.md)
- [Casual, idle and party](genres/casual-party.md)
- [Card and board](genres/card-board.md)
- [Puzzle](genres/puzzle.md)
- [Adventure, detective and escape room](genres/adventure-detective.md)
- [Narrative and visual novel](genres/narrative.md)
- [Rhythm](genres/rhythm.md)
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
- Tower defense paths, wave curves, targeting modes and gold: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/tower-defense/SKILL.md`.
- Card zones, effect order, shuffling and deck odds: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/card-game/SKILL.md`.
- Match, push, slide and merge boards, logic grids, undo, solvers: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/puzzle/SKILL.md`.
- Visual novel routes, saves, backlog, skip, reachable endings: the stored guide `third_party/awesome-gamedev-agent-skills/skills/genres/visual-novel/SKILL.md`.
- Characters, scenes, branching and whether a story is understood: [Playable drama](../story.md) and the [story check](../story-check.md).
- Sight lines, return paths, empty areas, time between decisions: [Level design](../design.md#level-design).
- Telegraphs, escape options, breathers, spawn tables and reset rules: [Encounter design](../design.md#encounter-design).
- Lag, prediction and reconnect: [Network and multiplayer](../network.md).
- Generated routes, progression across sessions, economy: [Procedural levels, progression and economies](../progression.md).
- Map and terrain algorithms, seeds and drop tables: the stored guide `third_party/awesome-gamedev-agent-skills/skills/disciplines/procedural-gen/SKILL.md`.
- Believable places: [World and graphics](../../../game-improve/references/world.md). Difficulty: [Difficulty modes and fairness](../../../game-improve/references/balance.md).
