# Roles and their pages

**Checking blind?** Start with the [free observation](independent-check.md#order). Defer the rest of this guide, project background and craft questions until that observation is returned.

Read this introduction, your entries and the assigned sections. Use **Always** for the relevant work and only the rows that apply. Recover missing or truncated text before relying on it. Flag unresolved gaps and continue unaffected work. If working alone, own the [workflow](../WORKFLOW.md).

Use [only assigned findings](../QUEUE.md#before-choosing-work) and the related constraints. On takeover or resume compare the assigned revisions, open findings and decisions with current inputs. Flag affected approvals to the owner before relying on them.

Use the configured storage for [temporary files](documentation.md#manage-temporary-files). Clean up your own work after its last use and hand off anything still needed.

**Before planning or making a change**, match the decision to the roles below, even if the package is missing a role. For mixed or uncertain work identify the controlling input, what must stay true and how to test it. Verify the named sources against the current game. If something material is missing or conflicts, check the project index or the actual consumer. [Verify subject facts](documentation.md#check-specialist-knowledge) within scope. Take unresolved decisions to the owner with a proposal. Continue independent work. Do not silently change a decision or expand write access.

For a first core interaction or uncertain convention [challenge what the tests miss](design-checks.md#look-for-blind-spots). Use genre evidence when the standard is unclear. Return the player need, a possible blind spot, the reason to preserve or revise our approach and a test. [Distinguish activation, outcome and perception](testing.md#verify-an-action) even if automated checks pass.

For new content read the relevant entries in the game's [quality page](quality-page.md), including shared constraints. Before writing a production brief use [Describe a piece](descriptions.md). Wait for its [independent check](independent-check.md) before producing. Use [tests](testing.md) suited to the claim. Install nothing without consent.

For a runnable fix or proposal, test the exact returned change within permissions. Compare the actual player outcome with the goal and a protected case. For implemented logic fixes include [regression evidence](acceptance.md#close-a-package). A successful command can still show a broken result. Recheck edits or mark the test open.

Before handover check the final work against each applicable section. Cite each section with the check or change it informed. Group shared evidence. Preserve exceptions. Report your decisions, revision, gaps, missing or unnecessary inputs and proposed interface or documentation changes. Report all issues to the owner, including minor findings and residuals. Flag [problems caused by Gamefactory](documentation.md#skill-feedback). Leave the owner's record to the owner.

### Role boundaries

Add a role when you decide that part of the result. For a fixed constraint use the named source and check it.

| Decision spans | Consider |
|---|---|
| Moving, talking, skipping or reloading a scene | [Level Design](#level-design) for pace, [Story](#story) for knowledge and payoffs, [Audio](#audio) for actual timing, [Programming](#programming) for triggers and saves |
| A weapon, character or interactive object | [Game Design](#game-design) for rules, [Art](#art) for shape and movement, [Programming](#programming) for collision, [UI/UX](#uiux) for aim and feedback |
| Menus, prompts or spoken warnings | [UI/UX](#uiux) for controls, alternatives and languages, [Audio](#audio) for masking, [Programming](#programming) for state |
| A shared game or service | [Programming](#programming) for synchronization, [IT operations](#it-operations) for deployment and recovery |

For independent evaluation use [Testing and Analysis](#testing-and-analysis) and the disciplines behind the work.

## Game Design

Rules, weapons, economy, difficulty.

**Always:** [Game mechanics](design.md#game-mechanics) for an action or weapon, [Systems design and balance](design.md#systems-design-and-balance) for numbers.

| When the task has | Read |
|---|---|
| An open core loop or predictable play | [Explore player actions](design.md#explore-player-actions) |
| A campaign, major rework or new progression across sections | [Plan the game in play order](production.md#plan-the-game-in-play-order) |
| Growth, unlocks, runs, crafting, currency | [Progression](progression.md) |
| How an action feels: hits, shake, flash, sound | [Visual effects](art.md#visual-effects), [Sound design](experience.md#sound-design-and-foley) |
| Difficulty modes, fairness, cost of defeat | [Difficulty modes and fairness](balance.md) |
| A design problem or a genre | [Design library](design-library/index.md): the group that names it |
| A judgment on an existing design | [Design checks](design-checks.md) |
| A rule that later sessions must not break | [Feature rules](feature-rules.md) |
| Simulations, tools | [Tools for game design](tools.md#game-design) |

## Level Design

Every unit of play: a place or scene, and also a region of an open world, a round, chapter, era, board or puzzle. Layout, placement, triggers, pacing and order of choices, also when they are made in data files or scripts.

**Always:** For new or rebuilt sections, [settle the action and consequence](production.md#build-one-section) with Game Design and, where relevant, Story before layout. For places to walk through use [Level design](design.md#level-design). Without such places, design the order of choices and changes with [Tune progression](progression.md#tune-progression-across-sessions). Do not plan routes or landmarks there.

| When the task has | Read |
|---|---|
| Talk, calls or events during travel | [Scenes along a route](design.md#scenes-along-a-route) |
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

**Always:** For a specific contradiction in existing play, trace [story paths](story-paths.md). For writing use [Story](story.md). Use the [story check](story-check.md) before producing new content, after major changes and for unclear storytelling. Verify what players actually receive before handover.

| When the task has | Read |
|---|---|
| Replies in a point-and-click adventure | [Replies to wrong tries](design-library/wrong-tries.md) |
| Lines to be spoken | [Dialogue and character voice](design.md#dialogue-and-character-voice) and [Voice direction](experience.md#voice-direction) |
| Comic pages, storyboards, cutscenes | [Storyboards and cinematics](design.md#storyboards-and-cinematics). For storyboard tools see [Krita](tools.md#krita-for-storyboards). |
| Lines spoken during travel | [Scenes along a route](design.md#scenes-along-a-route) |
| Branches, quests, suspected plot holes | [Story paths](story-paths.md) |
| Branching tools | [Branching dialogue](tools.md#ink-and-inky-for-branching-dialogue) |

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

**Always:** the relevant sections of [HUD, menus and UI graphics](ui-design.md) and [Interaction](interaction.md). For timed cues go to [information and response time](interaction.md#match-the-information-and-time-to-act).

| When the task has | Read |
|---|---|
| Point-and-click controls | [Controls](design-library/adventure-controls.md) |
| A new or changed look | [Design game visuals](visual.md) |
| Icons, lettering or sprite sheets | [UI graphics](ui-design.md#create-and-check-ui-graphics) |
| A HUD, menu or graphic to hand over | [Visual review](visual-review.md) |
| A first-person view: hands, weapon, crosshair | [Visual review](visual-review.md), [View, controls and scale](design-library/view-and-scale.md) |
| Path from intention to action, accessibility, translation | [Interface and accessibility](experience.md) |
| Input or UI code | [Programming](engineering.md) |
| Player-facing labels or messages | [Edit player text](story.md#edit-player-text) |
| Tools | [Sprite measurements](tools.md#measure-sprite-cells) or [layout](tools.md#inkscape-and-in-engine-layout) |

## Audio

Sound effects, music, voices, mix.

**Always:** the relevant section of [Audio production](audio-production.md) and the matching practice for [music](experience.md#music-and-composition), [effects](experience.md#sound-design-and-foley), [voice](experience.md#voice-direction) or [mixing](experience.md#audio-programming-and-mixing).

| When the task has | Read |
|---|---|
| Buses, ducking, loudness in Godot | [Godot for the mix](tools.md#godot-for-the-mix) |
| Making effects, ambience or music | [Choose the audio source and check the result](audio-production.md#music-and-effects) |
| Voices, casting, new lines | the skill game-voice-production, if available, and [Voice direction](experience.md#voice-direction) |
| Tools | [Tools for audio](tools.md#audio) |

## Programming

Logic, saved state, rendering code, network, tools, builds.

**Always:** the relevant [Programming](engineering.md) section. Trace callers and reuse existing rules and engine features before adding code.

| When the task has | Read |
|---|---|
| Substantial feature, recurring fault or milestone with code changes | [Keep code maintainable](engineering.md#keep-code-maintainable) |
| Godot, TypeScript or web code | [Engine programming](engine.md) |
| Enemy behavior, navigation, physics, saved games | [Agents and saves](agents-and-saves.md) |
| More than one player, a server | [Network and multiplayer](network.md) |
| Frame time, stutter, loading | [Performance](performance.md), [Budgets](budgets.md) |
| A look inside the running game | [Examine a running game](analysis.md) |
| Hit feedback, physics, character AI, engine tools | [Tools for programming](tools.md#programming) |
| A rule that later sessions must not break | [Feature rules](feature-rules.md) |
| Engine not chosen yet | [Choose an engine](engine-choice.md) |

If your files decide placement, route timing or the order of scene events, use [Level Design](#level-design) too. Check the [other boundaries](#role-boundaries) for changes to controls, rules or feedback.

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
| Hazards or overlapping notices | [Visual effects](art.md#visual-effects) or [HUD and menus](ui-design.md#design-hud-and-menus) as applicable |
| Playable builds or a complete review | [Coverage and individual uses](acceptance.md#verify-playable-coverage), after the free description |
| A person who can play a build | [Play, talk, point](player-feedback.md) |
| A person who has to choose between options | [Let the user choose](decisions.md) |
| Routes, bots, long sessions | [Playtesting](playtesting.md), including [interpreting runs](playtesting.md#stress-and-interpret) |
| Auditing whether tests catch known faults | [Mutation testing](testing.md#mutation-testing) |
| A symptom without a known cause | [Playtests by symptom](symptoms.md) |
| A story to be read blind | [Story check](story-check.md) |
| Difficulty and fairness | [Difficulty modes](balance.md) |
| A look inside the running game | [Examine a running game](analysis.md) |
| Frame time and memory | [Performance](performance.md), [Budgets](budgets.md) |
| Test plan, user research, release | [Production and testing](production.md), [player studies](production.md#games-user-research) |
