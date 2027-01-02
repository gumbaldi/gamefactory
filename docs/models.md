# Which model should run the Game Director?

[Overview](../README.md)

Your choices and project settings take priority. For a session with fixed settings, start the **Game Director on the strongest available class at medium effort**. Put general-purpose workers on the middle class at medium effort. If your agent offers a different range, choose the closest available setting. Effort controls how much reasoning the model can use.

## Choose by task

With per-task settings, choose for the hardest decision still open. A small change can require judgment about the whole game. A large batch of approved conversions can be routine.

| What the Director needs to decide | Class | Effort |
|---|---|---|
| A bounded correction or a factual question with no creative decision | Middle | Low to medium |
| The direction of a playable section, milestone or art review | Strongest | Medium |
| A new concept, major rework or a change that affects several sections | Strongest | High |

For example, correcting a misspelling in a hint is a bounded change. Deciding when that hint should reveal a clue may require tracing the entire story. For a fixed session, the Director can give that question to a specialist if the agent supports delegation. [Director settings](../skills/game-factory/references/team.md#the-game-directors-level)

## Fit the work to your budget

Tell the Director how much time, subscription usage and money the project may use. For example, ask it to estimate the cost of one playable section before extending the work to the full campaign. The [budget guide](../skills/game-factory/references/team.md#can-this-project-fit-the-budget) explains how to adjust scope using the result.

For [specialists](../skills/game-factory/references/team.md#choose-model-and-effort), an approved conversion can use the cheapest reliable class at low effort. Routine gameplay code uses the middle class at medium effort. A decision about shared multiplayer state goes to the strongest class at medium effort. If a result misses the target, look for missing information first. More effort helps with an unfinished approach. A bad judgment may need a stronger model.

Count setup, review and retries in the cost. [Add workers](../skills/game-factory/references/studio.md#scale-the-team) only where independent jobs are ready and someone can integrate the results.

## Local usage report

Run the optional [session reader](../tools/session_usage.py) from this repository with Python 3.9 or later. Give it the exact working directory of the game. It reads local logs and prints a table. It saves nothing and runs only when invoked.

```sh
python3 tools/session_usage.py /path/to/game
python3 tools/session_usage.py /path/to/game --since 2027-01-01 --sessions
```

The date includes samples from midnight UTC, even in sessions started earlier. Each row groups a source, role, model and recorded effort. Add `--sessions` to see individual IDs. A session can span rows. Samples are distinct usage updates or replies. New input includes cache writes. Output already includes any reasoning counted there.

The reader looks under `$CODEX_HOME/sessions` and the matching project in `$CLAUDE_CONFIG_DIR/projects` (defaults under `~/.codex` and `~/.claude`). It covers all recorded activity in that directory, including work outside the skill. Other working directories, deleted logs and missing counters can leave gaps. A question mark means an unknown label. Counter gaps include only the last reported sample.

Use comparable tasks and check acceptance and rework separately. Token counts alone cannot establish quality, prices or the share of a subscription used. A session ID can help locate the corresponding review. Keep reports local.
