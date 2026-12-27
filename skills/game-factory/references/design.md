# Design and direction

## Game Director and lead game designer

Derive a testable core action and deliberate exclusions from the concept. For a disputed decision, compare two versions of the same moment differing only in that decision. Reuse an existing version or rule cards where possible. Compare benefits, pace and production cost. Share the choice, strongest counterargument, quality to preserve and acceptance scene. After integration, check whether the rules actually reward the intended behavior.

## Explore player actions

For an open concept or predictable play, start with a moment worth retelling. “I tried ___ and that made ___ happen.” Before pitching, give each sketch a different decision, such as predicting a reaction, trading away an option or timing a release. For one, rule out the obvious solution while keeping the user's constraints. Borrow from another activity. Judge the ideas afterward.

Where strategy matters, [challenge the rule](concept.md#attack-the-rules) with a simple repeated tactic. Find two reachable situations that favor different moves. Check how often that difference matters in ordinary play. A rare exception may leave the tactic good enough.

Give the design owner the [agreed limit](team.md#project-budget). Planning alone authorizes no builds. [Confirm direction](concept.md#show-the-direction) once. Budget for independent brief review before building, a fresh checker's blind play and comparison with the brief afterward, and repairs. Bundle compatible reviews within each stage.

- **Tight.** Compare the obvious action and one alternative on paper. Reuse an existing scene for the cheapest decisive test.
- **Moderate.** Sketch a few one-line alternatives. Prototype only the strongest in a short scene with the timing, sound or dialogue the effect needs.
- **Exploratory.** Merge ideas that reward the same strategy. Name the competing decisions and what would favor each. Try both in the same scene. Drop weak ones early. Change the situation around a promising discovery. Can players deliberately repeat the surprise or find a new use?

For movement or discovery, try [free play](https://wileywiggins.com/documents/aet-333/How_to_Prototype_a_Game_in_Under_7_Days.pdf) (read 2026-12-26) inside the authorized prototype. What do people try again without goals or rewards? Restore normal play for acceptance.

Set [keep, change or stop criteria](concept.md#riskiest-assumptions) first. In the existing playtest observe without hints, then ask what the player remembers, tried and why. Preserve an unusual choice that works. Stop when another trial would not change the decision or the allowance is spent. Return the choice, decisive evidence and remaining doubt. Enjoyment remains unverified without human play.

## Game mechanics

Break a verb such as dodging into prerequisites, timing windows, cost, cancellation, feedback, and recovery. Sketch a state diagram and test with placeholders in the engine. Give the gameplay programmer an action table with examples. Try rapid repeated input, the last valid instant, and a plausible alternative action.

## Systems design and balance

Model resource flows, probability, growth rates, and feedback loops in spreadsheets or small Python simulations. Compare cautious and risky strategies using the same seeds, including edge cases. Report parameters with units, sensitivity to changes, and example runs. Verify in play that the numerical advantage is perceptible and that players can recover from an early mistake.

## Level design

This section is for places to walk through. A unit of play without them, such as an era in a strategy game or a set of puzzles, needs no routes or landmarks: design its course, with [Tune progression](progression.md#tune-progression-across-sessions).

Start from [what happens in this section](production.md#build-one-section). For example, a player must witness a theft, choose whether to give chase and recognize the thief later. That calls for a clear view of the act and a distinctive detail before the paths split. Try the fastest approach and the route that avoids the chase. Can the player still recognize the thief?

Use movement metrics, sightlines, and travel times to build a playable blockout in the engine editor or a tool such as Tiled for tile maps. Mark entrances, landmarks, elevations, return paths, and barriers. Give the environment artist a tested route with sightlines to preserve. Traverse it without markers, in reverse, and after rejoining. The `level-design` [outside guide](tools.md#outside-guides), if installed, adds jump measurement, pacing and soft-lock checks. For the shape of a space, fights, reused places and free exploration, pick blocks from the [design library](design-library/index.md).

Check large areas for emptiness. A decision changes what the player does through a choice of route, a threat, a find or a new target in view. Walk the critical path at normal speed and note each decision. Report the longest gap and where it happens. Compare it with a stretch that serves the same purpose and plays well. Preserve deliberate pauses for recovery, tension or storytelling. Fill, shorten or cut a stretch only when play reveals unwanted downtime. Map the walked routes and check what unused space contributes before removing it.

### Scenes along a route

For speech or events during travel, measure the window from cue to cutoff on every route to the goal, the shortest first. Before building, divide the length of each stretch by the actual speed at a walk and at a sprint. Include fast rides and skips. Compare the earliest arrival with all delays, lines and pauses. Allow time to perceive the last cue before the cutoff. If it does not fit, preserve fixed triggers, required lines and route constraints. Where permitted, shorten or move lines, make banter optional, change staging or give the player something meaningful to do. Flag unresolved conflicts. Avoid making players wait for speech.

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
