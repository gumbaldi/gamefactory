# Staffing examples for fictional games

## A short sorting game

The last free slot should force a choice. An independent brief checker describes the proposed rule freely, [plays a paper round](concept.md#attack-the-rules) and checks the brief against the intent and agreed quality. After clearance the Game Director builds the prototype alone and tests whether saving that slot is worthwhile. A fresh UI/UX checker [checks the result](independent-check.md). If the first misplaced item remains puzzling, correct and retest it. Unaided play with people remains a separate check.

## Several agents in the same Art role

A small research vessel needs an exterior deck with a working winch and a recognizable lifebuoy. The Game Director first defines camera distance, scale, interaction point, and walkable area on the blockout, then supplies a shared material sample and reference view.

| Agent | Role and specialty | Owned area | Acceptance criteria |
|---|---|---|---|
| model_winch | Art, 3D modeling, mechanical parts | art/winch/ | Crank turns about the correct axis and the handle is within reach |
| model_buoy | Art, 3D modeling, props | art/buoy/ | Silhouette remains recognizable in the bracket |
| model_deck | Art, 3D modeling, modular construction | art/deck/ | Modules meet without gaps and leave room to move |
| material_salt | Art, materials, painted metal | art/metal/ | Tiling is inconspicuous and the handle remains visible in grazing light |
| integration | Game Director, technical art | Import rules and shared scene | All exports fit together without manual scaling |

The three modelers work independently using the same role guide and placeholder material. Only the integration owner replaces it centrally. With two free slots, start with the deck and winch, then assign the buoy and material. Check whether the crank remains recognizable when approaching and backing away. If the mechanism is the only uncertainty, a winch sample and the Game Director are enough.

## A walk through town with a phone call

The scene plan, including the route and call, has independent clearance. The package says: a phone rings at the door, a brother explains the bet while the player walks to the pier, a guard waves them in, and all of it survives saving. It is written in a data file and two scripts, so it looks like programming.

| Agent | Roles | Owned area | Acceptance criteria |
|---|---|---|---|
| town_walk | Level Design and Programming | Scene data, triggers, their tests | The call fits the shortest route at a sprint; the guard is seen before he speaks; loading in the middle repeats nothing |
| check_walk | Testing and Analysis, for a piece of Level Design | Read-only | Walks both routes without the plan, then compares |

The Director supplies the approved call and its later payoff, the actual clip lengths, the movement settings and the save format, each with a revision and location. The worker uses [scenes along a route](design.md#scenes-along-a-route) to compare the shortest sprint with the sum of clips and pauses, then [resumes a save](engineering.md#saves-and-persistence) during the call. If the call runs long, ask Story which lines can move without losing the payoff. A new recording reopens timing and subtitle checks.

The checker sees only the playable route first. After the free response, supply the call, the expected payoff, route and save requirements and the applicable quality entries.

A second builder would touch the same files, so one agent takes both roles. For a whole district, Level Design would deliver a blockout with trigger places first and Programming the logic behind them.

## A cooperative music puzzle

Two players must sustain notes with staggered starts. The Game Director and Audio agent set the rhythm and timing tolerance. Programming and Audio receive the same timestamped event sequence. The Programming agent specializing in networking determines who confirms input. Audio designs the local attack and the shared resolution. Testing and Analysis then checks both perspectives under latency. A correct server result alone cannot show whether players understand how their actions fit together. Omit the networking task for a local-only version.

## Background and further reading

The nine specialist roles are a Gamefactory selection for small AI teams. The guides preserve the underlying professional specialties. Tool examples are suggestions. Install only what the project needs.

A date says when we last opened the page. Pages without one refused our automated request.

- [ScreenSkills, games career map](https://www.screenskills.com/media/4379/games-a2-current-inclusivity-web.pdf) and [technical artist profile](https://www.screenskills.com/job-profiles/browse/games/technical-art/technical-artist/) help separate art, production tools, and runtime programming when staffing a team.
- [The Level Design Book, Blockout](https://book.leveldesignbook.com/process/blockout) explains testing playable spaces before dressing them (read 2026-12-24). [inkle's interactive fiction tutorial](https://www.inklestudios.com/ink/web-tutorial/) shows how to try out branching sequences (read 2026-12-24).
- [Voice Acting Club, directing a live session](https://voiceactingclub.com/livesession/) describes voice tests and alternate takes (read 2026-12-24). [Audiokinetic, Wwise Project Adventure](https://www.audiokinetic.com/download/documents/WwiseProjectAdventure_en.pdf#page=168) illustrates musical transitions. Try the same principle in the existing mixer.
- [Glenn Fiedler, Snapshot Interpolation](https://gafferongames.com/post/snapshot_interpolation/) explains the trade-off between buffering and delay (read 2026-12-24). Test remote motion and local responsiveness separately.
- [IGDA, Best Practices for Game Localization](https://igda.org/resources-archive/best-practices-for-game-localization/), [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/basic/) (read 2026-12-24), and [Games User Research](https://gamesuserresearch.com/choose-the-right-playtest-method/) (read 2026-12-24) support work on accessibility, language context, and meaningful testing.
