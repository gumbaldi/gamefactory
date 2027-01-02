# Optional work records and checks

For shared work use [the project plan and shared queue](QUEUE.md).

## On-demand project report

On request, copy [report.py](assets/report.py) once into the game's `.gamefactory/`. Run `python3 .gamefactory/report.py` with Python 3.9+ to refresh `.gamefactory/report-current.html` from the current Markdown. Keep both local files out of Git and releases. Preserve tracked records in the same folder. Never schedule updates or maintain a second status record.

## Private task steps

These private records cannot carry a handoff to another checkout. For work spanning sessions without a suitable tracker, one writer can run `python3 <skill>/scripts/work.py` from the game root. Use a distinct task ID. Check that the project allows local files under `.gamefactory/work/` and keeps them private before writing. Otherwise use the [handoff](WORKFLOW.md#handoff-and-recovery) directly. Do not store private data in evidence.

For a single small piece or correction where [no independent check is due](references/independent-check.md#who-and-when), start `asset`, `content` or `line` with `--small`. The Director can then check their own work. The same steps, evidence and versions still apply. If the piece becomes the sample for a large series, reassess it in a new record without `--small`.

Append these arguments for a small standalone piece.

```text
start sign asset --small
pass sign scope director "Entrance sign, readable from the path"
pass sign quality director "Confirmed P2, compare at player scale"
pass sign brief artist "Entrance sketch" --version b2
pass sign brief-review director "Entrance direction and sightline checked" --version b2
require sign produce "Check texture budget"
pass sign produce artist "Export ready" "256 px within class limit" --version a3
pass sign test artist "Readable at target scale" --version a3
pass sign result-review director "Readable from the path, P2 met" --version a3
pass sign handover director "Standalone only, game placement open"
status sign
reopen sign brief
pending
```

`require` adds a requirement to a pending step. After the main evidence supply one quoted observation per added requirement in order. Use stable actor IDs. Give `--version` for a brief, script, export (`produce`), build (`integrate`) or take (`render`). Repeat that exact identifier for the corresponding review, listening check or asset/build test. On a `change`, `--version` is optional at `implement`. If supplied, repeat it at `test`.

By default the author cannot check their own brief or script. The result checker must be distinct from the author, brief checker, maker and integrator. The listener must be distinct from the script author, script checker and renderer. These rules also apply to existing records. A Director's own check never counts as independent.

`pending` lists open tasks and reports incompatible records separately with a nonzero exit. Inspect old records and reassess in a new task before reusing evidence. Preserve the originals outside the active work folder. `status` shows requirements and evidence. `reopen` deletes evidence from the named step onward in this record only. Preserve unresolved findings and correction counts in the task before reopening. Reassess dependent tasks yourself.

The helper compares labels and order. It cannot verify identities, source changes, blindness, evidence quality, actions outside it or cross-task dependencies. A passed record alone never grants acceptance.

## Section delivery

For an informed assignment, [read_sections.py](scripts/read_sections.py) reads named Markdown sections up to the next heading. Name required subsections separately. Use one root per call. Keep all guidance out of a blind first impression.

```sh
python3 -B "$skill/scripts/read_sections.py" --root "$skill" references/art.md#visual-effects references/ui-design.md#design-hud-and-menus
```

For an automatic check the host passes the independently assigned references to the same command with `--check`. Supply only the actual reader output delivered to that worker on standard input, after any truncation. Preserve section headers and boundaries. A conflicting copy of a required section fails the check. Never substitute a new read, an earlier assignment or the worker's own list. Exit 1 means missing or changed text, 2 invalid input. Recover affected sections and repeat dependent checks. Without trusted output, compare the worker's evidence with the source directly. Even a match shows delivery only. Verify application separately.

## Worker settings

For a live [launch check](scripts/check_launch.py) with [subscription limits](WORKFLOW.md#subscription-limits), the launcher supplies current percentages used as a separate top-level field alongside `plan` and `request`, for example `"usage": {"5h": 42, "7d": 71}`. Include each applicable window. Omit the field for settings-only checks. Keep usage out of saved records and worker messages. The helper rejects a supplied threshold breach or invalid reading. The caller must enforce the result, check freshness and confirm resets before resuming.

For an optional `assignment` record use independent JSON inputs on standard input. For `prepare` supply the approved plan, for `launch` the pending request. Use real identifiers. Example shape: `{"model":"middle","effort":"medium"}`. When only one control is available the **plan alone** may explain the other, for example `{"model":"middle","unavailable":{"effort":"fixed by runtime"}}`. The outgoing request must omit the restricted field. When neither control or the outgoing request can be inspected, use the [manual fallback](references/team.md#choose-model-and-effort) instead of this route.

```sh
python3 "$skill/scripts/work.py" start review-worker assignment
python3 "$skill/scripts/work.py" pass review-worker scope lead "Check the menu at two resolutions"
python3 "$skill/scripts/work.py" pass review-worker prepare lead "Read-only assignment" < plan.json
python3 "$skill/scripts/work.py" pass review-worker launch lead "Outgoing settings" < request.json
```

Send only that checked request on success. Reopen launch if sending fails. At `verify` compare actual reported settings with the request and record what remains unconfirmed. Leave unresolved mismatches pending.

## Shared test slots

Use one scheduler for each pool of interchangeable resources. Prefer the project's scheduler. For manual handoffs, the lead names each holder and the next eligible owner. Release only after the process and its children exit. Never reclaim a slot based on silence or elapsed time.

On one host, trusted collaborators can use [slots.py](scripts/slots.py) with Python 3.9+ and SQLite file locking. The lead starts once with all slots free and the previous scheduler drained. Use the same private local pool file outside disposable job directories. Run `python3 <skill>/scripts/slots.py <pool-file>` with one of these commands.

```text
init left right
request artist lighting build7 --watch shared.cfg
claim artist TICKET build7
release artist TICKET
```

- Request when ready. Keep the ticket private with the existing task ID. Supply the actual build identity and optionally watch small shared input files. Omit `--watch` when unnecessary. Prepare independent work if waiting.
- Each new `offers` entry reserves a slot for the oldest waiter. Notify that owner once if needed. The script sends no messages. Before starting, recheck holds and the actual build. Only a successful `claim` permits using the returned slot. For a withdrawn or stale request use `cancel OWNER TICKET` before claiming, then request again if needed.
- After exit, `release` even on failure. Check `changed` for modified or missing files. Keep affected tests open. Hashes compare snapshots at request, status, claim and release. They cannot detect intervening edits that were reverted. Use stable inputs throughout.
- Use `status` on interruption or uncertain delivery. Match tasks, owners, tickets, reservations and running flags to live processes. The lead can `pause` to block new requests, claims and offers. Coordinate safe stops separately. After confirming the former owner cannot resume and its processes have exited, the lead can release its running ticket or cancel an unclaimed one. Respect [all holds](WORKFLOW.md#subscription-limits) before `resume`. Recheck existing reservations in `status` and deliver new offers.

On errors, inspect the existing pool and resolve uncertainty before using a slot. Never initialize a competing pool. Retire the private file only after all users have stopped and the queue is empty.

## Playable coverage

Use the project's own comparison where available. Otherwise [check_coverage.py](scripts/check_coverage.py) compares three inputs in one JSON object on standard input. Run it from the game with Python 3. It writes no files.

- Build `expected` from the agreed scope and active sources, independently of the returns. Use one stable ID per **element, placement and state**. Include route, mode and target where they differ. Name the owner and each required check with its method (`view`, `play`, `listen` or `test`). Give different checks to different properties and methods.
- Supply the tested `observed_build` and unique `observed` IDs from actual instances and events. Keep evidence of where and how they were found. Reconcile aliases, additions and removals against the sources.
- Supply the latest review per ID and check, with its own build, method, reviewer, result (`passed`, `failed`, `temporary` or `open`) and precise evidence reference. Keep earlier attempts in the project. Change the build label when inputs, target or criteria change. For [unchanged properties](references/acceptance.md#verify-playable-coverage) give a current comparison referencing the original proof. Stale reviews still fail.

Example of a gap. The second placement still needs a reading in motion.

```json
{
  "build": "web-7",
  "expected": {
    "clock/east/dusk": {"owner": "art", "checks": {"read": "play"}},
    "clock/west/dusk": {"owner": "art", "checks": {"read": "play"}}
  },
  "observed_build": "web-7",
  "observed": ["clock/east/dusk", "clock/west/dusk"],
  "reviews": [
    {"id": "clock/east/dusk", "check": "read", "build": "web-7", "method": "play",
     "reviewer": "observer", "result": "passed", "evidence": "walk at 0:12, east time readable"}
  ]
}
```

Exit 1 shows the first five gaps and, if there are more, the total. Use `--all` for a complete local report and retrieve only relevant lines. Exit 2 reports invalid input. Resolve either before handoff. Exit 0 means the supplied records agree. The script cannot discover omitted content absent from all inputs, inspect evidence, verify independence or judge play. The Director still performs [the comparison in the game](references/acceptance.md#verify-playable-coverage).

## Shared queue for a game without a tracker

Use the [read-only queries](QUEUE.md#before-choosing-work) for takeover. For a game without a tracker, confirm a shared, approved location before initializing [project_queue.py](scripts/project_queue.py). It stores versionable JSON in `docs/work-queue/` by default. Keep secrets and personal data out. Register the actual scopes from the plan once. Example arguments for two packages follow.

```text
init board route
add F01 art "review 2, turn 3" "Last digit clipped" "Read during the turn" board route
status
status board
show F01
start F01 art
retest F01 web7
block F01 "Tablet offline" "Test unit connected"
resume F01
close F01 web7 tester PASS "Last digit readable in motion" PASS "Next value still fits" "Turn 3 replay at 12 seconds"
register later
add F02 art "board review 2" "Border seam outside text, all criteria met" "Inspect at next frame update" later
gate board route --expect F01
status later
show F01 --cycle 1
reopen F01 1 "New typeface clips the last digit"
```

Use an ordinary scope such as `later` in the same queue for [nonblocking follow-ups](QUEUE.md#decide-what-blocks-acceptance). Review them before handoff. Gate every required scope from the plan with its promised IDs and links. `gate all` also counts follow-ups and checks whether the entire queue is clear. If new evidence shows F02 obscures a required warning, use `include F02 board route` immediately. Both scopes now stay open. Reopen affected approvals and link the requirement. Keep existing stricter gates until an authorized change.

For planned work use `add` with `--kind task`, `test`, `assignment`, `decision` or `delivery`. The default is `finding`. The following example continues after initialization. The producer's return leaves the separate test outstanding.

```text
add T1 design "plan 3" "Show arrivals" "Check the live display" board --kind task
add T2 testing "plan 3" "Read at dusk" "Check both lighting states" board --kind test
require T1 T2
start T1 design
submit T1 web8
status board
```

- `register SCOPE ...` adds scopes. `include ID SCOPE ...` adds consumers. Include all parent scopes on the child first. Link active items with `require PARENT CHILD`. A required test must cover its direct parent's revision.
- `submit ID REVISION` marks a return for verification. `return ID REASON` releases an interrupted claim or failed check to OPEN. Check outstanding work before retrying.
- For `close` give a separate PASS and observed outcome for each check, then a precise evidence location. For tasks check the goal and its consumer. For findings check the original case and a protected neighbor. Every dependency must be accepted, including those behind archived items. Reopen affected consumers and recheck in dependency order.
- Closing saves `archive/ID/CYCLE.json`. Keep past cycles and reopen receipts unchanged in Git. For deliberate lookup use `show ID --cycle N`.
- After interruption check for a live writer before clearing an abandoned empty `.writing` directory. Retry an interrupted reopen with the reason in its receipt. Retry an interrupted close with identical evidence if inputs still match. For changed inputs use `reopen ID CYCLE REASON` on the matching closure and verify the new cycle from the changed input outward.
- `status` reads only active items. Optional filters are `--owner ROLE` and `--state STATE`. `gate SCOPE ...` or `gate all` checks all active items in the selection. Add `--expect` for promised IDs and links. This follows only their dependencies and checks the accepted cycles. Add `--base REV` for a shared handoff to check prior active IDs, new closures for those IDs, earlier archive integrity and reopen receipts. Verify the files in the delivered commit.
- The base comparison also shows changes in pending finding IDs for the selected scopes. An ID newly in scope or reopened since the checkpoint can enter the count. An ID pending at both checkpoints stays pending. Work that began and ended between them is invisible to this comparison. Check the actual results before counting verified closures.
- Exit 0 means the requested checks succeeded. The helper cannot discover omissions from every input, verify observations, infer authorization or coordinate clones. Follow [the Director's acceptance checks](QUEUE.md#before-leaving-or-accepting).
