# Design and direction

## Game Director and lead game designer

Derive a testable core action and deliberate exclusions from the concept. Use rule cards or an engine prototype to create two variants that differ only in the disputed decision. Compare benefits, pace, and production cost. Share the chosen variant, strongest counterargument, quality to preserve, and acceptance scene with everyone involved. After integration, check whether the rules actually reward the intended behavior.

## Game mechanics

Break a verb such as dodging into prerequisites, timing windows, cost, cancellation, feedback, and recovery. Sketch a state diagram and test with placeholders in the engine. Give the gameplay programmer an action table with examples. Try rapid repeated input, the last valid instant, and a plausible alternative action.

## Systems design and balance

Model resource flows, probability, growth rates, and feedback loops in spreadsheets or small Python simulations. Compare cautious and risky strategies using the same seeds, including edge cases. Report parameters with units, sensitivity to changes, and example runs. Verify in play that the numerical advantage is perceptible and that players can recover from an early mistake.

## Level design

This section is for places to walk through. A unit of play without them, such as an era in a strategy game or a set of puzzles, needs no routes or landmarks: design its course, with [Tune progression](progression.md#tune-progression-across-sessions).

Use movement metrics, sightlines, and travel times to build a playable blockout in the engine editor or a tool such as Tiled for tile maps. Mark entrances, landmarks, elevations, return paths, and barriers. Give the environment artist a tested route with sightlines to preserve. Traverse it without markers, in reverse, and after rejoining. The `level-design` [outside guide](tools.md#outside-guides), if installed, adds jump measurement, pacing and soft-lock checks. For the shape of a space, fights, reused places and free exploration, pick blocks from the [design library](design-library/index.md).

Check large areas for emptiness. A decision is a moment that changes what the player does: a choice of route, a threat, a find or a new target in view. Walk the critical path at normal speed and write down the time of each decision. Report the longest time between two decisions and where it happens. Take the limit from a stretch of this game that plays well. Fill, shorten or cut anything longer. Then draw the walked routes on the map. Floor that no route enters needs a reason to visit, or it can go.

### Scenes along a route

For speech or events during travel, measure the usable window from cue to cutoff on each route, including fast rides and skips. On foot calculate before building: the length of the route divided by the real speed, at a walk and at a sprint, against the summed length of all lines and pauses on it. Do it for every route to the goal, the shortest first. If it does not fit, shorten or move lines, lengthen the stay with something to do, or make lines optional; do not let the player wait for a queue of lines.

Then go through it as a player: every necessary line and sign is noticed while running, none starts in a fight, each speaker is visible or clearly heard from somewhere, and whatever is needed later has been seen before. Try skipping, turning back and dying in between.

## Encounter design

Arrange enemy roles, telegraphs, cover, escape options, and breathers in the blockout. Use a spawn table, timeline, and replay. Give AI and gameplay programmers triggers with reset rules. Test a slow approach, an aggressive one, and an interrupted attempt. Explain what players could perceive and avoid before taking a hit. For warnings, turns and positions use [Readable intention](design-library/readable-intention.md), [Taking turns](design-library/taking-turns.md) and [Fight positions](design-library/fight-positions.md). For shooter fights and weapon numbers the `fps-shooter` [outside guide](tools.md#outside-guides) goes deeper.

## Narrative design and storytelling

For a new scene or a branching quest, use [playable drama and nonlinear storytelling](story.md) to work out the change of tactic, the cost of a choice and its later payoff.

Tie motives, knowledge, conflict, and consequences to player actions. Map the branches in ink, Twine, or the existing quest system. Mark essential knowledge, optional clues, and alternative sequences. Deliver states and transitions with example playthroughs. Check whether skipping, dying, or loading leads to dead ends or characters knowing things they could never have learned.

## Storyboards and cinematics

Turn story beats into shots with perspective, gaze direction, duration, sound, and timing for returning control. Use Krita or Blender for a sequence of panels or a timed animatic. A panel that is generated or ordered needs a [full description](descriptions.md#picture-or-comic). Deliver numbered panels, camera notes, and event markers. Check eye guidance, reading time, and the return to gameplay in the target frame, including after skipping.

## Dialogue and character voice

Distinguish characters through diction, rhythm, intent, and unspoken conflict. Draft short alternatives in a dialogue editor or table. Give each line a stable ID, speaker, listener, trigger, prior knowledge, pronunciation, priority, and cooldown. Play the sequence with placeholder audio. Check interruptions, unintended repetition, and contradictions with the current game state.
