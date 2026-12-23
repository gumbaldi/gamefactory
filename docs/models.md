# Which model should run the Game Director?

[Overview](../README.md)

The Game Director is the agent that leads the work of the game-factory skill. It runs longest, so its level decides much of the cost. A level is a model plus its *effort*, that is, how long the model thinks.

The skills name no models, only the *cheapest*, *middle* and *strongest* class of the provider you use. So they also work with other providers and with later models. The classes and efforts are defined in [the Game Director's level](../skills/game-factory/references/team.md#the-game-directors-level). This page only adds provider names, as a suggestion as of December 2026.

| Work | Anthropic | OpenAI (not tested yet) | Any other provider |
|---|---|---|---|
| Small corrections | Sonnet, low to medium | Sol, low to medium | middle class |
| Milestones with an agreed concept | Sonnet, medium | Sol, medium | middle class, medium effort |
| New concept, large rework | Sonnet, high, plus one check by Opus, medium | Sol, high, plus one check by Astra, low to medium | middle class, high effort, plus one check by the strongest |

OpenAI's classes follow its [model guide](https://learn.chatgpt.com/docs/model-selection) (read 2026-12-23).

- The strongest class does not need to run the whole session. Single hard questions go to it. On a small subscription this matters most, because the Game Director runs longest.
- The Game Director compares its own level with the task at the start. If it is clearly too high or too low, it says so and asks once whether to go on anyway.
- It chooses the model and effort of each team member by task, see [Choose model and effort](../skills/game-factory/references/team.md#choose-model-and-effort).

What was compared, and with which limits: [evidence](evidence.md).
