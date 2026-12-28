# Keep track of open work

One short list in the game's existing plan or board is enough. It exists so that nothing important gets lost between sessions, not to document work.

## Before choosing work

Read the status and the open list. Settle interrupted work, unchecked returns and the user's latest words first. Then take what [matters most to players](#priority-in-play). In an inherited plan look for the first gap in the playable game and question steps that only refine details. Respect an order the user has set.

If the game uses [project_queue.py](scripts/project_queue.py), run it from the game root with Python 3.9 or newer. These read-only queries cover a takeover. For a custom location put `--dir PATH` before the command.

| Need | Arguments |
|---|---|
| Triage | `status board` shows counts and up to three rows. Follow `--offset N` as needed. Check the whole scope before filtering by owner. |
| Detail | `show P1` gives one active item, including its required IDs. |
| Handoff | `gate board --expect P1:T1 A1 --base REV` checks the scope, the planned link from P1 to its required test T1, separate assignment A1 and changes since the agreed checkpoint. |

Use the real scopes and derive expectations independently from the plan and reports. Plain IDs check presence and recorded dependencies. Name each required link to catch missing links. Omit `--base` if no prior queue revision exists. Exit 1 means pending work at a gate, 2 a failed check or operation. Neither clears the handoff. See [setup and updates](RECORDS.md#shared-queue-for-a-game-without-a-tracker) only when needed.

## Priority in play

| Priority | Effect | When |
|---|---|---|
| P0 | Crash, lost progress, a required path is blocked | now |
| P1 | It runs, but a core action, story event or decision does not work | next |
| P2 | A clear gain in play, clarity or look | with other work in the same place |
| P3 | Cosmetic, no effect on play | [final pass](WORKFLOW.md#production-priorities) on the whole game |

Judge by the effect on the player. A tiny label that hides the only exit is P0.

## What earns a row

A row is worth it if the point would otherwise be forgotten: a fault left open, a promise, a decision by the user, a dependency. Give it an ID, one line on the effect, its place and its owner. Merge duplicates. What is fixed at once needs no row. Ideas go to the roadmap.

## Decide what blocks acceptance

- **Blocks:** a crash, lost progress, a route that cannot be finished, a broken promise to the user, a failed technical test, a [severe fault](references/independent-check.md#severe-faults) in final work.
- **Does not block:** everything else. Note it with its effect and go on. For a rough build say that it is rough.

Never close or move a row to make a gate look clear.

## Finish the review

When the planned tests pass and nothing blocks, the package is done. Do not search for more. Give a playable moment at most two rounds of correction, then go on and let the user see it. If the list grows faster than it shrinks, look for the shared cause or ask whether the scope still fits.

## When attention shifts

- **The user writes.** Answer, and let running work go on unless they stop or redirect it. Save a decision at once, with its exact limits, before the next dependent action.
- **A worker returns.** Check it against its assignment before anything builds on it.
- **After a detour** go back to the interrupted work or note why not.

## During work

One owner per item and one writer per file. Before replacing a worker look for its partial work. A fix is done when the original failure is gone in the current build and its neighbor still works.

## Before leaving or accepting

Compare the list with what was promised. Name what is open, unchecked or waiting for the user. A clear list does not prove a good game: [play it](references/acceptance.md#judge-the-scene).
