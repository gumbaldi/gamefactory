# Repeatable reviews

Track one game across builds. Points express reasoned judgments on an ordinal scale: 8 is better than 4, not twice as good. Avoid percentages, averages, an overall score, and rankings across games. A reproducible loss of progress deserves its own warning even when the audio is outstanding.

## Define the profile before testing

Fix the audience, intended experience, section, device, input, settings, and test procedure. Give each category an observable target, which is worth 8 points. Include the starting state, seed or fixed sample, steps, repetitions, and type of evidence in each test. Decide what would disprove the finding. For human studies specify experience and group size. Use fresh, comparable participants for each first-play test.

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

Omit a campaign the game never intended to offer. Leave a promised but untested campaign open in the record and out of the report table. A confirmed missing core feature can be a supported criticism at the appropriate development stage. Score the same cause primarily once and discuss interactions in prose.

## Points from 0 to 10

| Points | Anchor |
|---|---|
| 0 | The game prevents the intended outcome or produces its opposite. |
| 1–2 | The outcome occurs only exceptionally, with help, or through a workaround. |
| 3–4 | The simple case works. An important agreed scenario fails. |
| 5–6 | All important scenarios work, but a flaw keeps getting in the player's way. |
| 7–8 | The target is met across the defined test: 7 with small flaws, 8 reliably. |
| 9–10 | Beyond the target, a distinctive, demonstrated benefit: 9 in some tested scenes, 10 in all of them, also under pressure and repetition. Explain the mechanism and its limit. More content alone is insufficient. |

First find the row that fits the evidence. In the rows 1–2, 3–4 and 5–6 take the lower number if the most serious flaw hits most attempts, otherwise the higher one. If the evidence conflicts too much or is missing, leave the category open: JSON `null` with the reason in `evidence`, and no row in the report table.

The lead critic sets one score per category after weighing the evidence of all critics, not by averaging. If a critic is 3 or more points away, the reason line names that score and why, for example “Newcomer: 3, did not find the preview.”

Consider an abstract tile game about quick, deliberate risk-taking. Story, an open world, and online features are outside its scope. For readability, 0 means no visible landing area, 2 visible only on pause, 3 visible at normal speed but mostly covered at endgame speed, 6 visible at both speeds with an effect that now and then covers it, 8 reliably visible at both, and 10 also requires demonstrably better planning thanks to the preview. Report changes in misplaced tiles separately as raw counts.

## Records and comparison

Tie each piece of evidence to the build actually tested. A historical report without a clear version can describe its original sample. Keep it out of the current checkout's measurements and the baseline for build comparisons. Leave those scores open in the current series.

Use one JSON object per run. The record is for machines and later comparison, the report for people; `score` equals the points in the report table. The record keeps every category of the profile, open ones too. This **fictional** example covers a single category. It gets 3 because the preview fails in most attempts at endgame speed.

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
    "Readability": {"score": 3, "evidence": "R7 00:43–00:46, effect obscures two of three previews at speed 8"}
  }
}
```

Save to the game repository only on request, then into `.gamefactory/reviews/`. Otherwise use a file outside it and tell the user where it is. Reuse the exact profile, including category names, for the next run. Collect fresh findings before looking at old scores. If the profile changes, start a new series or retest the earlier build under the new conditions.

From the skill directory run `python3 scripts/compare.py new.json` to validate a record or `python3 scripts/compare.py old.json new.json` to compare two. It prints per category whether the points increased, decreased or stayed unchanged, or “no comparison” if one run left it open. The script checks structure and profile equality. Verify that the tests actually ran under matching conditions. Explain each change with the scene, raw data, uncertainty, and side effects. An unchanged score can still hide important details. For mixed results, identify each gain and loss separately.
