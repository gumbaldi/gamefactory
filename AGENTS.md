# Gamefactory

Write every new or revised skill in English. This includes SKILL.md, metadata, invocation examples, instructions, references, filenames, code comments, diagnostics and sample data. Keep real external paths and identifiers intact. Respond to users in their language unless requested otherwise.

This repository follows project rules version `0.2.0-draft`. Its documentation level is `BASIC`, the standard level.

Work on `dev`: commit and push each finished change there. `main` holds only tested versions the owner agreed to, each merged from `dev` and marked with a tag.

Keep reusable methods in Gamefactory. Keep game-specific design decisions, assets, test data and reports in the game repository. Never name a game we build with it, its characters or its places in a tracked file or commit message. Lessons from it go in as general rules.

Tell agents what to achieve and what they must not do, and leave the way to them. Keep short what every session reads: SKILL.md, WORKFLOW.md and QUEUE.md. Detail that is needed only at times, such as the start of a project, a release or a special field, belongs on its own page or section and may be thorough. Link it where the need arises. Never cut useful knowledge just to save words.

Keep knowledge and duties apart. Knowledge says how something becomes good and may be detailed. A duty makes agents check, record, ask or wait. Each one costs time in every game, so add it only where leaving it out has done real harm, and prefer one check of a larger stretch to many of single pieces.

Outside guides are linked or installed, not copied into this repository. `tools/setup.py` installs them outside the repository in the version recorded in `sources.json`. Small text guides are fetched when a task needs them, everything else only on request. Never edit installed files. Put additions into our own guides and record every outside project in `sources.json`. Cite articles where they are used, with link and date read.

Skills must work in any agent, such as Claude Code or Codex. Describe the ability that is needed, not a product's command, tool name or model name. Tested commands of one setup belong in `.gamefactory/field-notes.md`, with version and date.

Keep small local records such as field notes, feedback and pointers in `.gamefactory/`. Put temporary files and working material in assigned storage using `skills/game-factory/scripts/scratch.py`. Keep pending work separate from disposable files. Check leftovers with `cleanup.py list`. Git ignores the folder here and a fresh clone does not have it, so no skill or tracked page may depend on it or link to it.

Note what stands out about a skill in `.gamefactory/findings.md`, one entry per observation with its date. Findings are material for later revisions, not rules. Change a skill because of one only after it has shown up again or was checked on purpose, unless it is a plain error, and then change no more than the finding needs.

During skill reviews, revisit deferred items in the local to-do list if present and raise those supported by new evidence. When asked to review field reports, read `.gamefactory/skill-feedback.jsonl` in the selected game repositories. Compare the evidence by skill, source and revision. Keep raw reports in the games.
