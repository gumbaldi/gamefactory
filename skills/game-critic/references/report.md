# Write the report

Use this order. Include only what someone needs to choose and make the next improvement; drop general prose, never evidence. Flag spoilers.

1. **Title and verdict.** One sentence on what the game achieves and what holds it back most.
2. **Scope.** One short note: build and local changes, mode, route, duration, device, how you tested, what you could see and hear, and how the critics worked.
3. **Strengths,** then **weaknesses.** Weaknesses stand in three groups, each with the most important first. A **defect** contradicts the intended behavior and was reproduced. A **design trade-off** works as intended but costs the player something. A **guess** lacks proof of its cause or effect.
4. **Points.** One line explaining the scale, then a compact table: category, points from 0 to 10, one line of reason. The line names the tested scene, what earned the points and what cost some. Leave out categories you did not test. Give no overall score; a total hides weaknesses.

Every finding, strength or weakness, has a [stable name](decisions.md#name-a-finding) and these fields. The [example](editorial.md#example-of-a-finding) shows one.

- **Scene and steps:** where, and what to do to see it again; for a weakness also expected and actual behavior.
- **Evidence:** what was seen, its kind and where it is stored, such as a time in a recording.
- **Effect on the player.**
- **Frequency:** such as 3 of 5 attempts, never just “often”; if nobody counted, write “not counted”. **Confidence:** high, medium or low, and why.
- **Priority:** high, medium or low, from harm to the game's goal, frequency and confidence. For a strength: how much would be lost without it.
- **Suggestion:** the smallest useful change, its cost and what it must not damage. For a strength: how to keep it or where to reuse it. For a guess: the test that separates the possible causes.
- **Check for success:** what someone can observe afterwards. For a strength: what would show that it got lost.
- **Views,** only if the critics disagree: who says what, and why.

A full review or a benchmark also fills the [JSON record](benchmark.md#records-and-comparison), with the same points as the table. Hand it over as a separate file, never inside the report. For a repeat run add the comparison and explain each change. A narrow question gets only the findings that answer it, and points only on request.

### Partial test

Write “partial test” into the title. Say in the scope note what blocked the game and which alternative you tried. If there is no play to judge, one critic is enough. Give points only to categories whose own test ran: a guided menu does not show how the game teaches play, and title art does not show whether combat is readable. Call simulation results “simulation” wherever they appear; they describe the rules, not play, and earn no points on their own. A failed start is a defect, not a category with 0 points. Do not list what could not be judged. If no category earns points, leave out the table and use the title “Diagnostic findings only (partial test)”.

## Ask what happens with each finding

After the report, not inside it, ask the user to adopt, discuss or reject each finding, by name. Adopting a strength means to protect it and follow its suggestion. One reply may answer all of them. Store the answers as described in [Decisions about findings](decisions.md). Silence is no answer. Stop there: game-factory implements adopted findings when the user asks for it.
