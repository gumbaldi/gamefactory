# Which model should run the Game Director?

[Overview](../README.md)

The Game Director is the agent that leads the work of the game-factory skill. It runs longest, so its level decides much of the cost. A level is a model plus its *effort*, that is, how long the model thinks.

The skills name no models, only the *cheapest*, *middle* and *strongest* class of the provider you use. So they also work with other providers and with later models. The classes and efforts are defined in [the Game Director's level](../skills/game-factory/references/team.md#the-game-directors-level). This page only adds provider names, as a suggestion as of December 2026.

## Fixed settings for a standing team

For long-running sessions, keep the lead stable and [scale the team by the kind of work](../skills/game-factory/references/studio.md#scale-the-team). These examples illustrate the [skill defaults](../skills/game-factory/references/team.md#choose-model-and-effort). Actual savings depend on retries and review time.

| Role | Anthropic example | OpenAI example | Relative class and effort |
|---|---|---|---|
| Game Director | Opus, medium | Astra, medium | Strongest, medium |
| General-purpose worker | Sonnet, medium | Sol, medium | Middle, medium |

Check the task before assigning it. For example, give multiplayer synchronization to the lead or a qualified specialist from the start. Keep required independent checks separate.

## Options for individual tasks on a limited budget

| Work | Anthropic | OpenAI (not tested yet) | Any other provider |
|---|---|---|---|
| Small corrections | Sonnet, low to medium | Sol, low to medium | middle class |
| Milestones with an agreed concept | Sonnet, medium | Sol, medium | middle class, medium effort |
| New concept, large rework | Sonnet, high, plus one check by Opus, medium | Sol, high, plus one check by Astra, low to medium | middle class, high effort, plus one check by the strongest |

OpenAI's classes follow its [model guide](https://learn.chatgpt.com/docs/model-selection) (read 2026-12-23).

- The strongest class does not need to run the whole session. Single hard questions go to it. On a small subscription this matters most, because the Game Director runs longest.
- Respect fixed settings. Ask only when a required capability or budget needs user action.
- The Game Director [chooses each worker's model and effort](../skills/game-factory/references/team.md#choose-model-and-effort) by task.

The [evidence](evidence.md) explains what was compared and where the results are limited.

## Local usage report

Run the optional [session reader](../tools/session_usage.py) from this repository with Python 3.9 or later. Give it the exact working directory of the game. It reads local logs and prints a table. It saves nothing and runs only when invoked.

```sh
python3 tools/session_usage.py /path/to/game
python3 tools/session_usage.py /path/to/game --since 2026-12-01 --sessions
```

The date includes samples from midnight UTC, even in sessions started earlier. Each row groups a source, role, model and recorded effort. Add `--sessions` to see individual IDs. A session can span rows. Samples are distinct usage updates or replies. New input includes cache writes. Output already includes any reasoning counted there.

The reader looks under `$CODEX_HOME/sessions` and the matching project in `$CLAUDE_CONFIG_DIR/projects` (defaults under `~/.codex` and `~/.claude`). It covers all recorded activity in that directory, including work outside the skill. Other working directories, deleted logs and missing counters can leave gaps. A question mark means an unknown label. Counter gaps include only the last reported sample.

Use comparable tasks and check acceptance and rework separately. Token counts alone cannot establish quality, prices or the share of a subscription used. A session ID can help locate the corresponding review. Keep reports local.
