# Play, talk, point

Let a person play a build, say what they think and point at what they mean. Build the next step from that. Use it for any genre as soon as something is playable. Bots and checkers find what is broken. Whether it is fun, clear or right for this game is decided by the person playing.

## The loop

1. **One question.** Name what this session should answer, such as “Is it clear where to go after the bridge?” Build only what the question needs.
2. **Check that the session can happen.** The build starts, the route can be finished, progress is safe and nothing crashes. Fix what fails. Leave out verdicts on fun or taste.
3. **Play for 10 to 15 minutes.** The player presses one key whenever something comes to mind. The game stops, the microphone opens and the mouse becomes a pointer. The same key goes on with the game. Do not explain or defend anything before or during play.
4. **Confirm.** The player sees each remark with its picture, corrects misheard words and picks up to three to fix next. The rest goes to the [existing list](../QUEUE.md#what-earns-a-row).
5. **Record, then start fresh.** Write the result into the [handoff](../WORKFLOW.md#handoff-and-recovery): confirmed points in the player's words with object and place, what was praised, accepted sections, the next step and where the recording lies. Save it as a [recovery point](documentation.md#save-a-recovery-point). Then continue in a new session that reads only this record and what it links. Renew long-running workers at the same time. Start it yourself where supported. Otherwise give the user one line to paste.
6. **Fix those together** and start the next session at the same place with the same question. Show the same view before and after, taken with [`view`](#adapter).

Between two sessions work on alone through as many packages as the plan allows. Prepare the next session only when the answer changes what is built next.

After three rounds compare points settled, points that came back and effort spent. If the same point returns twice, ask what the player expected before changing it again.

The player's confirmed points outrank findings by checkers on taste, pace and difficulty. Broken saves, crashes, blocked progress and [severe faults](independent-check.md#severe-faults) are always fixed. Ask a fresh person before a section counts as finished, since someone who knows the game no longer sees what is unclear. If nobody is available, say so and let the user decide.

## Rough or final

Every new section starts **rough**: simple layout, existing or provisional assets, meant to be played and changed. Mark it as rough in the existing plan. It needs the checks in step 2 of the loop and no others.

It becomes **final work** when the user has played it and accepts its route, or tells you to go on without playing. Note who decided and when. Final assets and [one independent look](independent-check.md#who-and-when) follow. If the user cannot play for a while, ask early whether you may go on without it, so nothing waits needlessly.

## Choose how to connect the game

| Game | Start with | What is known about a pointed place |
|---|---|---|
| Browser build drawn on a canvas | `serve --game FOLDER --out SESSIONS` | Picture and place in it. With an [adapter](#adapter) also object, room and situation |
| Browser game made of page elements | the same with `--capture tab` | the same |
| Any other program | `serve --out SESSIONS --capture window`, then share its window | Picture and place in it. The game keeps running. Pause it by hand, switch to the recorder and press the key there |

From the skill directory run `python3 scripts/playtest.py serve --help` for all options. It serves the game and the recorder on this computer only. Give the player the printed link. Keep `SESSIONS` outside version control.

- Translate the interface with `--labels`. The keys stand at the top of `assets/playtest/recorder.js` and `assets/playtest/review.html`.
- Choose a `--key` the game does not use. Add `--pad-button` for games played with a gamepad.
- By default the microphone is only open while pointing. Use `--voice always` where stopping would destroy what is tested, such as rhythm, racing or online play. Ask the player for headphones then, or the game's own voices end up in the text.
- Use `--isolated` if the build needs threads.

## Adapter

Without an adapter the picture still shows exactly what was meant. With one the agent also learns which object it was. The page of the game sets `window.playtest`. Every part is optional and may return a promise.

| Part | Does |
|---|---|
| `freeze()` | Stops time, sound and input. Returns `false` if the game has to run on |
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

Run `await playtestSelfCheck()` in the recorder page, or drive it with a browser tool. It stops the game, picks every target and compares the state.

- Every target in plain view gives its own name. Something hidden behind another thing is a fair miss. Look at the picture to decide. Try about 20 targets across several scenes, including a moving one, the interface and an empty spot.
- `stateUnchanged` is true. Clicks while pointing move, fire and select nothing.
- The game goes on afterwards with its mouse and keys, also from a menu, a cutscene and the loading screen.
- Speak one sentence and point during one word. The report puts the mark next to that word.

Repeat this after a change to rendering, input or pause.

## From voice to work

1. Run `python3 scripts/playtest_transcribe.py SESSION --language CODE`. Read the words before passing them on. A moment without words where the player clearly spoke needs another run or a question. It needs [faster-whisper](https://github.com/SYSTRAN/faster-whisper) in its own Python environment. Version 1.2.1 worked with `av` 16.0.1 and failed with `av` 19. Add `--download` once to fetch the model. Afterwards it works without a connection. Any other recognizer may write the same `transcript.json`.
2. Run `python3 scripts/playtest.py report SESSION`. Send the player `/playtest/review.html?session=NAME` on the same server. Saving there updates the report.
3. Read `report.md`. A circle names its middle and lists everything found inside under `circled`. The picture decides what was meant. `[1]` in the words marks when the player pointed, and the same number names the place. Open only the pictures of the points being worked on.
4. For each point quote the words, name the object and say what will change. Enter every confirmed point into the project's list of open work, with the picture's name. Keep the observation apart from your explanation of it. If words, object and picture do not agree, or recognition is marked as unclear, ask one short question with the picture.
5. Protect what the player praised. Name it in the assignment as unchanged.

Sound, timing and feel cannot be pointed at. The words and the situation at that moment carry them. In online play only the picture stops.

## Privacy

Voice, pictures and text stay in the session folder. Whatever the agent reads from it goes to the service that runs the agent. Tell the player this before the first session. Never commit or upload recordings. Delete them only when the player agrees.
