# Play, talk, point

Let a person play a build, say what they think and point at what they mean. Build the next step from that. Use it for any genre as soon as something is playable. Bots and checkers find what is broken. Whether it is fun, clear or right for this game is decided by the person playing.

## The loop

1. **One question.** Name what this session should answer, such as “Is it clear where to go after the bridge?” Build only what the question needs.
2. **Check that the session can happen.** The build starts, the route can be finished, progress is safe and nothing crashes. Fix what fails. Leave out verdicts on fun or taste.
3. **Play for 10 to 15 minutes.** The player presses one key whenever something comes to mind, then talks and points at the picture. Pause the game if possible. In shared play the other players carry on. The same key returns to play. Do not explain or defend anything before or during play.
4. **Confirm.** The player sees each remark with its picture, corrects misheard words and may mark what matters most. That is all they have to do.
5. **Take the direction from it.** [Work out what the remarks mean for the whole game](#from-remarks-to-direction).
6. **Keep the result.** Preserve what the player praised or accepted and their confirmed remarks in their words, with the object, place and any recording location. Link the result and [current decisions](documentation.md#use-one-set-of-facts) from the [handoff](../WORKFLOW.md#handoff-and-recovery) with the next step. Save a [recovery point](documentation.md#save-a-recovery-point).
7. **Work on alone, in large steps.** Fix the points everywhere they apply, then build on through as many packages as the plan allows, following the directions. The next session should show clearly more game, not the same place with three repairs. Show the most important corrections as before and after, taken with [`view`](#adapter).

Ask for the next session when there is something new worth playing or when the answer changes what is built next.

## From remarks to direction

Read the remarks together with the praise and earlier decisions. The player knows what it felt like. You can often see why it happened and what a change would cost elsewhere.

**A wish can point to a different problem.** “Could we slow down the kitchen? I never see what my partner needs.” Slowing the whole game would spoil the rush the other cook loves. If orders disappear as soon as someone picks them up, leaving the unfinished dishes visible might give both cooks time to plan. A quicker win tells little here. Seeing one cook start the garnish while the other still has both hands full would be a good sign.

**One cause can affect many places.** Fix the cause and the other places it affects. If a lamp floats, look at what else uses the same placement rule. If one character knows a secret too early, check who knows what elsewhere. Add a test where one can catch it.

**A direction can grow from several remarks.** “The harbor is dead”, “nice, the cook is swearing” and “why is nobody here” suggest places should show people going about their own business. That may change the next town and leave the abandoned lighthouse perfectly quiet.

**Use your judgment.** Within the [promises](concept.md#compare-with-the-promises) and budget, choose what to try, bring forward or drop. Explain a trade-off when it matters and recommend a way through it. Go ahead with fixes and reversible work within the agreed direction. When you infer a new direction, get the user's agreement before expensive or hard-to-undo work. Only the user can change a fixed promise.

**Do not overdo it.** Praise for one thing is no order to put it everywhere. Try a preference in one more place before applying it throughout. A new idea can coexist with an earlier decision until the user actually revises it. If the cause is uncertain, test it before rebuilding much.

After three rounds compare points settled, points that came back and effort spent. If the same point returns twice, ask what the player expected before changing it again.

The player's confirmed points outrank findings by checkers on taste, pace and difficulty. Broken saves, crashes, blocked progress and [severe faults](independent-check.md#severe-faults) are always fixed. Ask a fresh person before a section counts as finished, since someone who knows the game no longer sees what is unclear. If nobody is available, say so and let the user decide.

## What reaches the user

The user sets the direction and judges larger stretches in play. They do not inspect parts.

| Goes to the user | Does not. The Director decides and goes on |
|---|---|
| **Look and sound of the game,** once, as one bundle: a short playable stretch where pictures, shapes, sound and voices work together. Again only if the direction changes | Single models, pictures, textures, sounds, takes, lines, menus and animations, also of main characters |
| **A larger finished stretch,** such as a section, a chapter, a new system with its content, or several rounds | Every package, every fix, every variant |
| **Directions** taken from their remarks, and a promise that no longer holds | How a direction is carried out |
| Spending, publishing, deleting | Anything easy to undo within the agreed direction |

Choose among variants yourself by the agreed direction, in the place where they will be used, and move on. If the user wants to decide something personally, such as the face of the hero, they say so in the [start check](concept.md#the-start-check). Ask for no approval of single pieces otherwise, **also where a guide speaks of approval, a choice or an audition.** What nobody has listened to is named in one line at the next session.

## Test and improve per stretch

Checking each piece as it is made costs more than it finds. Work in this rhythm:

1. **Build a larger stretch in one go.** Meanwhile only make sure it runs. New rules, saves and network code get their technical tests at once.
2. **Walk through it once as a player** and look at everything together: shapes, pictures, sound, texts, story, pace. Note what bothers you, sorted by effect.
3. **Improve it in one round.** Fix what breaks play and what clearly disturbs, wherever it occurs. Then run the technical tests for the stretch.
4. **Go on** to the next stretch or hand it to the user. No second round for small things. They go to the [final pass](../WORKFLOW.md#production-priorities).

## Rough or final

Every new section starts **rough**: simple layout, existing or provisional assets, meant to be played and changed. Mark it as rough in the existing plan. It needs the checks in step 2 of the loop and no others.

It becomes **final work** when the user has played it and accepts its route, or tells you to go on without playing. Note who decided and when. Final assets and [one independent look](independent-check.md#who-and-when) follow. If the user cannot play for a while, ask early whether you may go on without it, so nothing waits needlessly.

## Choose how to connect the game

| Game | Start with | What is known about a pointed place |
|---|---|---|
| Browser build drawn on a canvas | `serve --game FOLDER --out SESSIONS` | Picture and place in it. With an [adapter](#adapter) also object, room and situation |
| Browser game made of page elements | the same with `--capture tab` | the same |
| Any other program | `serve --out SESSIONS --capture window`, then share its window | Picture and place in it. The game keeps running. Pause it by hand, switch to the recorder and press the key there |

From the skill directory run `python3 scripts/playtest.py serve --help` for all options. It serves the game and the recorder on this computer only. Give the player the printed link. Use a retained directory on [private storage](documentation.md#manage-temporary-files) for `SESSIONS`. Keep recordings out of version control and disposable jobs.

- Translate the interface with `--labels`. The keys stand at the top of `assets/playtest/recorder.js` and `assets/playtest/review.html`.
- Choose a `--key` the game does not use. Add `--pad-button` for games played with a gamepad.
- By default the microphone is only open while pointing. Use `--voice always` where stopping would destroy what is tested, such as rhythm, racing or online play. Ask the player for headphones then, or the game's own voices end up in the text.
- For pointing and typing without microphone access use `--voice off`. When there is no microphone recording, **Finish** offers a direct link to review the notes. Skip transcription.
- Use `--isolated` if the build needs threads.

Canvas capture follows the largest visible canvas, including one inside a frame from the same origin. Put the adapter in the page that owns it. For menus outside that canvas, several views at once or a mix of HTML and game graphics, capture the tab and put the adapter in the outer game page. Share only the game tab or window.

### Identify what the player saw

Give each export a distinct package ID, for example a digest of its packaged code and assets. Embed it during export. A checkout can move on while a browser still runs yesterday's build. Have `state()` return the loaded ID as `build` and the current option as `variant`, for example `{build: "export-42", variant: "wide-bridge", place: "crossing"}`. Keep both labels short and free of private data. A full URL can contain access tokens.

The report and review show these labels per remark. Speech during play uses the latest recorded state at the end of the remark. For a fixed build without this information, supply `--build` and `--variant` when starting the recorder. These session defaults cannot detect a change during play.

## Adapter

Without an adapter the picture still shows exactly what was meant. With one the agent also learns which object it was. The page of the game sets `window.playtest`. Every part is optional and may return a promise.

| Part | Does |
|---|---|
| `freeze()` | Stops time, sound and input. Returns `false` without changing the game if it has to run on |
| `resume()` | Goes on where it stopped |
| `state()` | Returns what is needed to come back here: place, position, view, score, tools, opponents, last lines and sounds |
| `pick(x, y)` | Returns `{object, label?, …}` for a place counted from 0 to 1 across the game. Changes nothing |
| `view(camera)` | Looks from a `camera` that `state()` returned, for a picture of the same place before and after a change. `null` goes back |
| `targets()` | Returns some known things in view as `[{object, x, y}]` for the check below |

Enable it only through a switch such as `?playtest`. For Godot 4.4 or later copy `assets/playtest/godot_adapter.gd` into the game. It finds the nearest visible triangle, flat sprites and interface elements. Give it the game's own names through its callbacks.

Name things the way the project's files name them. Think of the smallest thing a player would want changed:

| Genre | Object | Place | Situation |
|---|---|---|---|
| Shooter, adventure in 3D | enemy, prop, wall with material | room, 3D point | health, weapon, opponents, task |
| Platformer | tile, platform, hazard | level, cell | speed, last jump, checkpoint |
| Racing | vehicle, curve, sign | track section, lap time | speed, position, tires |
| Strategy, building | unit, building, field | map cell | resources, orders, turn |
| Cards, board, puzzle | card, piece, cell | zone, board position | hand, legal moves, turn, seed |
| Story, text, point-and-click | line, choice, hotspot | scene, passage | choices so far, inventory |
| Rhythm | note, lane | song, bar and beat | offset of the last hits, combo |
| Menus everywhere | button, value, text | page | focus, input device |

## Check before the first session

Run `await playtestSelfCheck()` in the recorder page, or drive it with a browser tool. If the game pauses, it picks every target and compares the state.

- Every target in plain view gives its own name. Something hidden behind another thing is a fair miss. Look at the picture to decide. Try about 20 targets across several scenes, including a moving one, the interface and an empty spot.
- `stateUnchanged` is true. Clicks while pointing move, fire and select nothing.
- The game goes on afterwards with its mouse and keys, also from a menu, a cutscene and the loading screen.
- Speak one sentence and point during one word. The report puts the mark next to that word.

Repeat this after a change to rendering, input or pause.

For a live session try a moving target. The recorder says **Picture only** if the adapter cannot pause, fails or is absent. It keeps coordinates on the still image and skips object lookup and resume. Looking up the object later could identify a different player. Check that the session continues and controls return.

## From voice to work

1. Run `python3 scripts/playtest_transcribe.py SESSION --language CODE`. Read the words before passing them on. A moment without words where the player clearly spoke needs another run or a question. It needs [faster-whisper](https://github.com/SYSTRAN/faster-whisper) in its own Python environment. Version 1.2.1 worked with `av` 16.0.1 and failed with `av` 19. Add `--download` once to fetch the model. Afterwards it works without a connection. Any other recognizer may write the same `transcript.json`.
2. Run `python3 scripts/playtest.py report SESSION`. Send the player `/playtest/review.html?session=NAME` on the same server. Saving there updates the report.
3. Read `report.md`. A circle names its middle and lists everything found inside under `circled`. The picture decides what was meant. `[1]` in the words marks when the player pointed, and the same number names the place. Open only the pictures of the points being worked on.
4. For each point quote the words, name the object and say what will change. Enter every confirmed point into the project's list of open work, with the picture's name and the other places where the same applies. Keep the observation apart from your explanation of it. If words, object and picture do not agree, or recognition is marked as unclear, ask one short question with the picture.
5. Protect what the player praised. Name it in the assignment as unchanged.

Sound, timing and feel cannot be pointed at. The words and the situation at that moment carry them. In online play only the picture stops.

## Privacy

Voice, pictures and text stay in the session folder. Whatever the agent reads from it goes to the service that runs the agent. Tell the player this before the first session. Never commit or upload recordings. Delete them only when the player agrees.
