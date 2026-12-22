# Repeatable reviews

Track one game across builds. Scores express reasoned judgments on an ordinal scale. Avoid percentages, averages, and rankings across games. A reproducible loss of progress deserves its own warning even when the audio is outstanding.

## Define the profile before testing

Fix the audience, intended experience, section, device, input, settings, and test procedure. Give each category an observable target for score 3. Include the starting state, seed or fixed sample, steps, repetitions, and type of evidence in each test. Decide what would disprove the finding. For human studies specify experience and group size. Use fresh, comparable participants for each first-play test.

| Category | Question and cross-check |
|---|---|
| Identity and promise | Which moment makes this game recognizable? Look for it beyond the showcase scene. |
| Core decisions | What do I give up, and what do I get? Change the conditions and see if another choice becomes worthwhile. For expressive play, test creative freedom. |
| Controls and game feel | Does the response match the intention? Try individual, rapid, and interrupted inputs, then repeat the action under load. |
| Learning and orientation | Are the goal, rule, and cause of failure clear without prior knowledge? Observe the first independent use after the tutorial. |
| Challenge and fairness | What information was available before failure? Change only the strategy and see whether skill pays off. |
| Pacing and scope | Where do pressure and relief alternate? Log repetition without new decisions, waiting time, and the trip back after a defeat. |
| Progression and economy | Does a reward change later plans? Compare recovery after a mistake with the advantage of an early lucky break. |
| Space and encounters | Do sight lines, obstacles, and opponents make options clear? Retrace the route or take an unusual path. |
| Narrative and themes | What does acting in the world reveal about it and its characters? Test that reading against a consequence, a skipped conversation, or a different sequence. |
| Visuals and style | Do hierarchy, movement, and mood survive the busiest scene? Check from gameplay distance and under different lighting. |
| Sound, voice, and music | What does the audio tell me or make me feel? Check overlap, spatial direction, and the tenth repetition of a line. Score components separately in music games. |
| Usability and access | Can players perform key actions, correct mistakes, and return with remapped controls, on a small screen, or without color cues? |
| Multiplayer | Does my contribution change other players' options? Compare a practiced team, an uncoordinated group, and a player leaving. |
| Technical reliability | Does an action survive frame-time spikes, device changes, disconnection, or loading? Separate intended play conditions from diagnostics. |
| Respect for time and money | Can players pause, leave, and understand purchase consequences? Check pressure from deadlines, grind, and lost progress. |

Briefly explain omissions. Omit a campaign the game never intended to offer. Leave a promised but untested campaign open. A confirmed missing core feature can be a supported criticism at the appropriate development stage. Score the same cause primarily once and discuss interactions in prose.

## Scoring

- **0** The game prevents the intended outcome or produces its opposite.
- **1** The outcome occurs only exceptionally, with help, or through a workaround.
- **2** Partial success. An important agreed scenario fails.
- **3** The game reliably meets the target across the defined test.
- **4** The game also delivers a distinctive, demonstrated benefit beyond the target. Explain the mechanism and its limit. More content alone is insufficient.
- **Open** Evidence is missing. Use JSON `null` with a reason in `evidence`. Explain uncertainty when evidence conflicts and leave the score open if needed.

Consider an abstract tile game about quick, deliberate risk-taking. Story, an open world, and online features are outside its scope. For readability, 0 means no visible landing area, 1 means visible only on pause, 2 means visible at normal speed alone, 3 includes endgame speed, and 4 also requires demonstrably better planning thanks to the preview. Report changes in misplaced tiles separately as raw counts.

## Records and comparison

Tie each piece of evidence to the build actually tested. A historical report without a clear version can describe its original sample. Keep it out of the current checkout's measurements and the baseline for build comparisons. Leave those scores open in the current series.

Use one JSON object per run. This **fictional** example covers a single category.

```json
{
  "build": "demo-a",
  "profile": {
    "game": "Tile Trial",
    "goal": "Experienced players make decisions under time pressure",
    "environment": "Desktop A, 1280x720, 60 Hz, keyboard, default colors",
    "categories": {
      "Readability": {
        "test": "Replay R7, seed 4, center of board, three placements each at speeds 1 and 8, video review",
        "target": "Preview stays visible until placement at both speeds"
      }
    }
  },
  "findings": {
    "Readability": {"score": 2, "evidence": "R7 00:43–00:46, effect obscures two of three previews at speed 8"}
  }
}
```

Save to the game repository only on request. Otherwise include the record in the review or use temporary files. Reuse the exact profile, including category names, for the next run. Collect fresh findings before looking at old scores. If the profile changes, start a new series or retest the earlier build under the new conditions.

From the skill directory run `python3 scripts/compare.py new.json` to validate a record or `python3 scripts/compare.py old.json new.json` to compare two. The script checks structure and profile equality. Verify that the tests actually ran under matching conditions. Explain each change with the scene, raw data, uncertainty, and side effects. An unchanged score can still hide important details. For mixed results, identify each gain and loss separately.
