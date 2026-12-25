# Decisions about findings

A review is an opinion. The user decides what becomes work, and the answer is kept so that nobody has to give it twice. It lives in `.gamefactory/review-decisions.md` of the game. This is a private note on one computer: Git ignores it, and a second clone does not have it.

## Name a finding

Use a short English name from place and problem, such as `shop-autosort-fills-last-slot`. Leave out number, priority and suggestion, because these change. The same cause in the same place keeps its name in every later review, so look into the file before you invent a new one.

## Use earlier decisions

Read the file only after all critics have delivered, so that it does not steer them. If it is missing, go on without it.

- **Rejected:** leave the finding out of the report, unless new evidence speaks against the reason for the rejection: another scene, a stronger effect, a higher frequency, or a change in the game after which the reason no longer holds. A newer build alone is not enough. Then name the earlier decision and the new evidence. Seeing the same thing again, or another critic saying it, is not new. If it cost points, the reason line says only “includes a point you rejected”.
- **Adopted:** run its check for success in the current build. If it passes, say so in one line. If not, report the finding again; it stays adopted, so do not ask again.
- **Discuss:** report the finding and put the open question to the user again.

## Store the answer

Write entries in English unless the project's own instructions name another documentation language. Each entry carries the whole finding, so that it can be implemented in a later session without the report. Copy the fields from the report. This example shows the form:

```markdown
## shop-autosort-fills-last-slot

- **Decision:** 2026-01-15, build demo-a: discuss. Reason: may confuse beginners.
- **Decision:** 2026-01-20, build demo-b: adopted. Reason: the slot is the core of the game.
- **Kind and priority:** design trade-off, high
- **Scene and steps:** Shop after round 3. Leave one slot empty, buy any card. Expected: the card waits for a choice. Actual: auto-sort fills the last slot.
- **Evidence:** direct play, recording R3 at 04:12
- **Frequency:** 4 of 4 purchases with one free slot. **Confidence:** high, repeated by the lead critic.
- **Effect on the player:** The choice to keep the slot open is taken away.
- **Suggestion:** Show the target slot before buying, without another click for routine purchases.
- **Check for success:** In five purchases with one free slot the player can name the target slot before paying.
- **Views:** Genre fan: breaks the core decision. Newcomer: welcome help.
```

- The decision is `adopted`, `discuss` or `rejected`, with date, tested build and reason. Ask once for the reason of a rejection; if there is none, write “none given”.
- A new answer adds a line below the older ones. The last one counts.
- A finding without an answer is undecided. Do not store it and never guess an answer. If you cannot ask the user, for example as an agent working for another one, hand the findings over as undecided.
- Read the file again right before writing and keep all other entries.

## Find the file and keep Git clean

The file lives in the game's main checkout, also when you work in another worktree (a second working folder of the same repository). Before writing, run this as a script in the game's root folder, the one that holds or would hold `.gamefactory/`:

```sh
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || { echo "NO-GIT"; exit; }
main=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
[ "$(git -C "$main" rev-parse --is-inside-work-tree 2>/dev/null)" = true ] || main=$(git rev-parse --show-toplevel)
file=$main/$(git rev-parse --show-prefix).gamefactory/review-decisions.md
if git -C "$main" ls-files --error-unmatch "$file" >/dev/null 2>&1 ||
   git ls-files --error-unmatch .gamefactory/review-decisions.md >/dev/null 2>&1; then
  echo "TRACKED $file"
else
  if ! git -C "$main" check-ignore -q "$file"; then
    exclude=$(git rev-parse --git-path info/exclude)
    mkdir -p "$(dirname "$exclude")"
    printf '\n**/.gamefactory/review-decisions.md\n' >>"$exclude"
  fi
  git -C "$main" check-ignore -q "$file" && echo "READY $file" || echo "NOT-IGNORED $file"
fi
```

The three lines after the first find the path; that is enough for reading. The one with `--show-toplevel` covers repositories whose first entry is no working folder, such as a submodule. The rest adds the file to Git's local exclude list, never to `.gitignore`, because a review must not change tracked files.

- **READY:** create the folder if needed and write.
- **TRACKED** (Git already manages the file) or **NOT-IGNORED** (a rule of the game overrides the exclude list): do not write. Tell the user the path and the reason, and give the new entries in your answer. You may still read the file.
- **NO-GIT:** the game is not in a Git repository. Write to `.gamefactory/review-decisions.md` in its root folder.
