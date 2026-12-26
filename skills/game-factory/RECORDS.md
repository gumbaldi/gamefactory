# Optional local work records

Prefer the existing task plan. For work spanning sessions without a suitable tracker, one writer can run `python3 <skill>/scripts/work.py` from the game root. Use a distinct task ID. Check that the project allows local files under `.gamefactory/work/` and keeps them private before writing. Otherwise use the [handoff](WORKFLOW.md#handoff-and-recovery) directly. Do not store private data in evidence.

Append the arguments below. Example for a standalone piece:

```text
start sign asset
pass sign scope director "Entrance sign, readable from the path"
pass sign quality director "Confirmed P2, compare at player scale"
pass sign brief artist "Entrance sketch" --version b2
pass sign brief-review editor "Exit direction and sightline checked" --version b2
require sign produce "Check texture budget"
pass sign produce artist "Export ready" "256 px within class limit" --version a3
pass sign test artist "Readable at target scale" --version a3
pass sign result-review observer "Free reading and P2 match" --version a3
pass sign handover director "Standalone only, game placement open"
status sign
reopen sign brief
pending
```

`require` adds a requirement to a pending step. After the main evidence supply one quoted observation per added requirement in order. Use stable actor IDs. Give `--version` for a brief, script, export (`produce`), build (`integrate`) or take (`render`). Repeat that exact identifier for the corresponding review, listening check or asset/build test. On a `change`, `--version` is optional at `implement`. If supplied, repeat it at `test`. The result checker must be distinct from the author, brief checker, maker and integrator. The listener must be distinct from the script author, script checker and renderer.

`pending` lists open tasks and reports incompatible records separately with a nonzero exit. Inspect old records and reassess in a new task before reusing evidence. Preserve the originals outside the active work folder. `status` shows requirements and evidence. `reopen` deletes evidence from the named step onward in this record only. Preserve unresolved findings and correction counts in the task before reopening. Reassess dependent tasks yourself.

The helper compares labels and order. It cannot verify identities, source changes, blindness, evidence quality, actions outside it or cross-task dependencies. A passed record alone never grants acceptance.

## Worker settings

For an optional `assignment` record use independent JSON inputs on standard input. For `prepare` supply the approved plan, for `launch` the pending request. Use real identifiers. Example shape: `{"model":"middle","effort":"medium"}`. When only one control is available the **plan alone** may explain the other, for example `{"model":"middle","unavailable":{"effort":"fixed by runtime"}}`. The outgoing request must omit the restricted field. When neither control or the outgoing request can be inspected, use the [manual fallback](references/team.md#choose-model-and-effort) instead of this route.

```sh
python3 "$skill/scripts/work.py" start review-worker assignment
python3 "$skill/scripts/work.py" pass review-worker scope lead "Check the menu at two resolutions"
python3 "$skill/scripts/work.py" pass review-worker prepare lead "Read-only assignment" < plan.json
python3 "$skill/scripts/work.py" pass review-worker launch lead "Outgoing settings" < request.json
```

Send only that checked request on success. Reopen launch if sending fails. At `verify` compare actual reported settings with the request and record what remains unconfirmed. Leave unresolved mismatches pending.
