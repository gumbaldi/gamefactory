# Roles and their pages

For the specialist who gets an assignment, and for the Game Director who writes it. Find each role of your task below. Read its **Always** pages before you start, then every row whose need occurs in your task, and only those. If the assignment names no role, choose by what the player will notice in the result and say so in the report. Pages the assignment names come on top.

In the report name the pages you read and one thing you checked or changed because of each. A needed page that is missing here is a finding for the report.

Everyone: how to test is in [Automated playtests](testing.md). If you make something players see, hear or have to understand, first read your areas' sections of the game's [quality page](quality-page.md), usually `.gamefactory/quality.md`; before you hand over, go through the pages named here for your kind of piece again. Before you write the text a piece is generated or ordered from, such as a picture or sound prompt, read [Describe a piece](descriptions.md). Someone else [checks your work](independent-check.md) before it counts as finished. Tools and [outside guides](tools.md#outside-guides) are options; install nothing without consent.

## Game Design

Rules, weapons, economy, difficulty.

**Always:** [Game mechanics](design.md#game-mechanics) for an action or weapon, [Systems design and balance](design.md#systems-design-and-balance) for numbers.

| When the task has | Read |
|---|---|
| Growth, unlocks, runs, crafting, currency | [Progression](progression.md) |
| How an action feels: hits, shake, flash, sound | [Visual effects](art.md#visual-effects), [Sound design](experience.md#sound-design-and-foley) |
| Difficulty modes, fairness, cost of defeat | [Difficulty modes and fairness](balance.md) |
| A design problem or a genre | [Design library](design-library/index.md): the group that names it |
| A judgment on an existing design | [Design checks](design-checks.md) |
| A rule that later sessions must not break | [Feature rules](feature-rules.md) |
| Simulations, tools | [Tools for game design](tools.md#game-design) |

## Level Design

Every unit of play: a place or scene, and also a region of an open world, a round, chapter, era, board or puzzle. Layout, placement, triggers, pacing and order of choices, also when they are made in data files or scripts.

**Always:** for places to walk through, [Level design](design.md#level-design). Without such places, design the course: what becomes possible when, what changes and what the player decides next, with [Tune progression](progression.md#tune-progression-across-sessions). Do not plan routes or landmarks there.

| When the task has | Read |
|---|---|
| Talk, calls or events while the player walks | [Scenes along a route](design.md#scenes-along-a-route) |
| Enemies or threats | [Encounter design](design.md#encounter-design) |
| A new or rebuilt space, a fight area, exploration | [Design library](design-library/index.md): the blocks that fit |
| A region or large world to travel | [Long trips](design-library/long-trips.md) |
| A room of a point-and-click adventure | [Stage picture](design-library/stage-picture.md), [replies to wrong tries](design-library/wrong-tries.md) |
| A place used again | [Returning to a place](design-library/returning-to-a-place.md) |
| Connected places: level, arena, town, map | [Connection map](design-library/connection-map.md); strategy maps also [Bases and chokes](design-library/bases-and-chokes.md) |
| A chapter, era or stage of development | [Unlocks](design-library/unlocks.md), [Power against challenge](design-library/power-curve.md), [Goals near and far](design-library/goal-horizons.md) |
| A round, match, board, puzzle or a set of them; a whole genre | [Design library](design-library/index.md): its genre card, then the blocks that fit |
| A place that should feel lived in, or looks broken | [Bring the world to life](world.md) |
| Generated maps | [Progression and procedural levels](progression.md) |
| Conditions, switches, locks that could trap the player | [Route checks](playtesting.md) |
| Blockout and timing in the engine | [Level tools](tools.md#level-design) |

## Story

Plot, characters, scenes, dialogue.

**Always:** [Story](story.md), and [Story check](story-check.md) before you hand over.

| When the task has | Read |
|---|---|
| Replies in a point-and-click adventure | [Replies to wrong tries](design-library/wrong-tries.md) |
| Lines to be spoken | [Dialogue and character voice](design.md#dialogue-and-character-voice) and [Voice direction](experience.md#voice-direction) |
| Comic pages, storyboards, cutscenes | [Storyboards and cinematics](design.md#storyboards-and-cinematics) |
| Lines spoken while the player walks | [Scenes along a route](design.md#scenes-along-a-route) |
| Branches, quests, suspected plot holes | [Story paths](story-paths.md) |
| Branching tools | [Tools for story](tools.md#story) |

## Art

Pictures, models, materials, animation, light, effects.

**Always:** [Design game visuals](visual.md) and the section of [Art](art.md) for the kind of work.

| When the task has | Read |
|---|---|
| A room picture for a point-and-click adventure | [Stage picture](design-library/stage-picture.md) |
| A new 3D object or a change to one | [Reference pictures and handover](reference-art.md) and [Blender workshop](blender.md) |
| A figure, face, rig, movement, generated model, shader | [Characters and surfaces](characters.md) |
| Limits for triangles, textures, effects | [Performance budgets](budgets.md) |
| A new look, or no written style yet | [Style guide](style-guide.md) |
| A picture, texture, figure or graphic to hand over, or to compare with the approved look | [Visual review](visual-review.md) |
| A symbol, icon, frame or other graphic element | [UI graphics](ui-design.md#create-and-check-ui-graphics) |
| A scene that looks empty or broken | [Bring the world to life](world.md) |
| Tools for pictures and models | [Tools for art](tools.md#art), [Free tools](free-tools.md) |

## UI/UX

HUD, menus, controls, accessibility, languages.

**Always:** [HUD, menus and UI graphics](ui-design.md) and [Interaction](interaction.md).

| When the task has | Read |
|---|---|
| Point-and-click controls | [Controls](design-library/adventure-controls.md) |
| A new or changed look | [Design game visuals](visual.md) |
| A HUD, menu or graphic to hand over | [Visual review](visual-review.md) |
| A first-person view: hands, weapon, crosshair | [Visual review](visual-review.md), [View, controls and scale](design-library/view-and-scale.md) |
| Path from intention to action, accessibility, translation | [Interface and accessibility](experience.md) |
| Input or UI code | [Programming](engineering.md) |
| Tools | [Tools for UI/UX](tools.md#uiux) |

## Audio

Sound effects, music, voices, mix.

**Always:** [Audio production](audio-production.md) and the section of [Audio](experience.md#music-and-composition) for the kind of work.

| When the task has | Read |
|---|---|
| Buses, ducking, loudness in Godot | [Godot for the mix](tools.md#godot-for-the-mix) |
| Generating effects or music | [Installed outside tools](tools.md#installed-outside-tools) |
| Voices, casting, new lines | the skill game-voice-production, if available, and [Voice direction](experience.md#voice-direction) |
| Tools | [Tools for audio](tools.md#audio) |

## Programming

Logic, saved state, rendering code, network, tools, builds.

**Always:** the section of [Programming](engineering.md) for the kind of work.

| When the task has | Read |
|---|---|
| Godot, TypeScript or web code | [Engine programming](engine.md) |
| Enemy behavior, navigation, physics, saved games | [Agents and saves](agents-and-saves.md) |
| More than one player, a server | [Network and multiplayer](network.md) |
| Frame time, stutter, loading | [Performance](performance.md), [Budgets](budgets.md) |
| A look inside the running game | [Examine a running game](analysis.md) |
| Hit feedback, physics, character AI, engine tools | [Tools for programming](tools.md#programming) |
| A rule that later sessions must not break | [Feature rules](feature-rules.md) |
| Engine not chosen yet | [Choose an engine](engine-choice.md) |

If your files also decide where someone stands, what the player hears or how long a walk takes, you do Level Design as well: read that role too.

## IT operations

Deployment, maintenance and security of everything reachable over a network.

**Always:** [Deployment, maintenance and security](operations.md).

| When the task has | Read |
|---|---|
| An operations page to write or update | [Template](operations-template.md) |
| Game traffic, sessions, recovery | [Network and multiplayer](network.md) |

## Testing and Analysis

Checks by someone who did not build it, measurements, player studies.

**Always:** [Check by someone else](independent-check.md) for content, [Automated playtests](testing.md) for behavior. To check a piece, also read the **Always** pages of the role that made it, its rows for this kind of piece and the [quality page](quality-page.md) sections of its areas, but only after your first free description of the piece.

| When the task has | Read |
|---|---|
| A picture, texture, HUD, menu or first-person view to check | [Visual review](visual-review.md), after the free description |
| Routes, bots, long sessions | [Playtesting](playtesting.md) |
| A symptom without a known cause | [Playtests by symptom](symptoms.md) |
| A story to be read blind | [Story check](story-check.md) |
| Difficulty and fairness | [Difficulty modes](balance.md) |
| A look inside the running game | [Examine a running game](analysis.md) |
| Frame time and memory | [Performance](performance.md), [Budgets](budgets.md) |
| Test plan, user research, release | [Production and testing](production.md) |
