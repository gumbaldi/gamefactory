# Design library

Short blocks for design problems, any genre and engine. Find your problem and read the two to five blocks that fit. For a whole game: its genre card (for a mix, both cards and [Mixing genres](mixing-genres.md)), then at most five blocks for the riskiest questions; open another only when the plan hits its problem. A small, clear task (one value, fault or detail) needs none. The blocks describe effects and costs, not taste: goal, audience and style come from the project's concept. Leave out what it does without. Before handing over a plan, recalculate it: distance divided by speed for every reaction and walk, jumps with a margin, text against sketch. A passed check does not prove fun.

## Shape of a space

- A level, arena or map plays as one path; forks change nothing: [Connection map](connection-map.md)
- A revisited area feels like padding: [Returning to a place](returning-to-a-place.md)
- In flight or free space, players lose up, down or the goal, or are hit from nowhere: [Space without ground](open-space.md)
- Travel across a large world is empty or a corridor: [Long trips](long-trips.md)
- Spaces play cramped or empty, or things happen faster than the player can see and turn: [View, controls and scale](view-and-scale.md)

## Moving

- Nobody passes on a track, or one error ends the race: [Racing lines and passing places](racing-line.md)
- Jumps and dashes work alone, but a run stops and starts: [Movement chains](move-chains.md)

## Fights

- The player finds one good spot, often the doorway, and stays: [Fight positions](fight-positions.md)
- Weapons, units or enemies differ on paper, not in the space: [Range and sight](range-and-sight.md)
- One close attack beats everything, or a wall or ledge traps: [Reach, timing and edges](reach-and-edges.md)

## Playing together or against each other

- Players die on arrival or are waited for: [Spawn fairness](spawn-fairness.md)
- Pickups or control points are ignored or decide the match: [Contested places and item timing](contested-places.md)
- Partners play alone side by side, or one waits: [Shared tasks and roles](shared-tasks.md)

## Exploring without fights

- Exploring freely, players stall, miss a vital clue or tick off rooms: [Open leads](open-leads.md)
- A seen place is used up and its people just wait: [Routines to learn](routines.md)

## Puzzles, secrets and rhythm

- Players have one thing left to try, or can no longer finish: [Chart of what depends on what](puzzle-chain.md)
- A puzzle's answer is called unfair or looked up: [Fair clues and hints](fair-hints.md)
- A puzzle rule is explained, missed or never combined: [A puzzle that teaches its rule](rule-lessons.md)
- A place is decorated but tells nothing of its past: [A past told by traces](traces.md)
- A big discovery passes unnoticed: [The moment a secret comes out](reveal.md)
- Hits in time are judged wrong: [Input on the beat](beat-timing.md)
- Notes feel random or come without warning: [A chart that follows the music](beat-chart.md)

## Point-and-click scenes

- Actions take many steps, or players hunt for what reacts: [Point-and-click controls](adventure-controls.md)
- The figure walks on walls, or usable things look like decoration: [The stage picture of a room](stage-picture.md)
- Wrong tries meet silence or one stock line: [Replies to wrong tries](wrong-tries.md)

## Characters the game controls

To build them: [Game AI and navigation](../engineering.md#game-ai-and-navigation); deeper: the [outside guides](../tools.md#outside-guides) `game-ai` (model, senses, paths) and `ai-behavior-trees-utility-ai` (trees, scores). Faults: [Explain a pursuit](../agents-and-saves.md#explain-a-pursuit). A language model as a character's brain is a separate subject (cost, delay, safety).

- Characters feel stupid, or a bigger decision system is tempting: [Simplest model that looks clever](simplest-model.md)
- Attacks or moves come out of nowhere: [Readable intention](readable-intention.md)
- A group strikes all at once, or waits politely: [Taking turns in a group](taking-turns.md)
- Guards flip between blind and all-knowing: [Alarm and calm again](alarm-levels.md)
- A companion is annoying, in the way or useless: [Companions that help](companions.md)
- People ignore what the player did: [Inhabitants who remember](remembering-people.md)
- A computer opponent plays aimlessly or seems to cheat: [Computer opponent](computer-opponent.md)

## Strategy, towers and building

- One start is better, or one spot on the map decides everything: [Bases, chokes and open ground](bases-and-chokes.md)
- Players lose to what they could not know, or nothing is hidden: [Scouting and hidden information](scouting.md)
- The first advantage decides, or a settled match drags on: [A lead that can still be caught](runaway-lead.md)
- Building more of the same solves everything: [Production chains and bottlenecks](production-chain.md)
- Buildings or towers go anywhere, or one layout is always copied: [Placement that matters](placement.md)
- Something goes wrong and the player cannot tell why: [Systems the player can trace](traceable-systems.md)
- A running system gets dull, or disaster comes from nowhere: [Crises that can be prepared for](crises.md)
- Turns or minutes fill up with chores: [Decisions as the empire grows](decision-load.md)

## Progress over hours

**No purchases by default.** Plan the game without item shops, paid shortcuts, downloadable extras, or timers and daily rewards that serve sales. Add them only if the project's concept asks for them explicitly; the library has no blocks for them.

- The middle drags, or there is no reason to go on: [Goals near and far](goal-horizons.md)
- New things feel like bigger numbers, or stay unused: [Unlocks that open decisions](unlocks.md)
- Late challenges turn trivial or into a slog: [Power against challenge](power-curve.md)
- Nobody spends the currency, or nothing is affordable: [Currency that gets spent](currency-sinks.md)

## Starting, failing and playing again

- Newcomers read, wait or leave before playing: [The first minutes](first-minutes.md)
- Failure repeats known stretches, spirals or means nothing: [Getting going again](after-failure.md)
- Runs blur, or carried strength replaces skill: [What a run leaves behind](between-runs.md)
- Nothing is left after one time through: [A reason to play again](replay.md)

## A game that adapts

For games that differ each time or answer the world or the player; not for equal competition, fixed puzzles or a one-time authored sequence.

- Nobody can say why the game chose something (read this first): [What may adapt](adapting-rules.md)
- Threats come at a flat rate, pile up or are learned by heart: [Pressure and calm](pressure-and-calm.md)
- Weaker players stall and strong ones coast: [Difficulty that adapts](adapting-difficulty.md)
- The story shall react, but events contradict each other: [Story pieces in any order](story-pieces.md)
- The world waits, and every reaction is scripted: [A world that acts on itself](acting-world.md)
- Deeds change nothing between factions: [Groups that remember](group-memory.md)
- Each run shall differ, but generated content is unbeatable or all alike: [Levels, tasks and rewards from parts](assembled-content.md)
- The game offers what this player does not care for: [Offers that fit the player](play-style.md)

## Genre cards

For a whole game or a mix of genres: what carries it, first blocks, a cheap first test. A single task skips them.

- Two genres run side by side or get in each other's way: [Mixing genres](mixing-genres.md)

[Shooter](genres/shooter.md), [action adventure and stealth](genres/action-adventure-stealth.md), [platformer](genres/platformer.md), [fighting and brawler](genres/fighting-brawler.md), [racing and driving](genres/racing-driving.md), [real-time strategy](genres/real-time-strategy.md), [turn-based strategy, 4X and tactics](genres/turn-based-strategy.md), [tower defense](genres/tower-defense.md), [city, factory and management](genres/builder-management.md), [flight and space](genres/flight-space.md), [sports and physics](genres/sports-physics.md), [role-playing](genres/role-playing.md), [roguelike and run-based](genres/roguelike.md), [survival, crafting and horror](genres/survival-horror.md), [casual, idle and party](genres/casual-party.md), [card and board](genres/card-board.md), [puzzle](genres/puzzle.md), [adventure, detective and escape room](genres/adventure-detective.md), [narrative and visual novel](genres/narrative.md), [rhythm](genres/rhythm.md), [multiplayer in any genre](genres/multiplayer.md).

## Covered elsewhere

Our page comes first. "Deeper" names an [outside guide](../tools.md#outside-guides): read the rules there before you use or offer one.

- Movement measurements, blockout, teaching a mechanic, gating, soft locks, landmarks, tension curve: [Level design](../design.md#level-design); deeper: `level-design`
- Jump feel, forgiveness windows, gap sizes, wall jumps: [platformer card](genres/platformer.md), [Game mechanics](../design.md#game-mechanics); deeper: `platformer`
- Shot model, time to kill, recoil, spread: [shooter card](genres/shooter.md), [Game mechanics](../design.md#game-mechanics); deeper: `fps-shooter`
- Fixed step, jitter, objects passing through walls: [Godot simulation](../tools.md#godot-simulation-animation-and-rendering); deeper: `physics-tuning`
- Character stats, damage formulas, level curves, loot, quests: [role-playing card](genres/role-playing.md), [progression](../progression.md); deeper: `rpg`
- Run seeds, floor checks, turn order, field of view, run and profile saves: [roguelike card](genres/roguelike.md), [saved worlds](../agents-and-saves.md); deeper: `roguelike`
- Needs, recipes, spoilage, building, raid pacing: [survival card](genres/survival-horror.md), [progression](../progression.md); deeper: `survival-crafting`
- Tower defense paths, wave curves, targeting, gold: [tower defense card](genres/tower-defense.md); deeper: `tower-defense`
- Card zones, effect order, shuffling, deck odds: [card and board card](genres/card-board.md); deeper: `card-game`
- Match, push, slide and merge boards, logic grids, undo, solvers: [puzzle card](genres/puzzle.md); deeper: `puzzle`
- Visual novel routes, saves, backlog, skip, reachable endings: [narrative card](genres/narrative.md), [Playable drama](../story.md); deeper: `visual-novel`
- Map and terrain algorithms, seeds, drop tables: [Levels from parts](assembled-content.md), [procedural levels](../progression.md); deeper: `procedural-gen`
- Characters, scenes, branching, whether a story is understood: [Playable drama](../story.md), [story check](../story-check.md)
- Jokes that fall flat, allusions: [Humor and allusions](../story.md#humor-and-allusions)
- Sight lines, return paths, empty areas, time between decisions: [Level design](../design.md#level-design)
- Telegraphs, escape options, breathers, spawn tables, reset rules: [Encounter design](../design.md#encounter-design)
- Lag, prediction, reconnect: [Network and multiplayer](../network.md)
- Generated routes, progression across sessions, economy: [Procedural levels, progression and economies](../progression.md)
- Believable places: [World and graphics](../world.md)
- Difficulty modes: [Difficulty modes and fairness](../balance.md)
