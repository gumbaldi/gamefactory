# Studio collaboration

Agents that talk to each other read only [Rules for everyone](#rules-for-everyone). The rest is for the Game Director.

## Rules for everyone

- **Work from the assignment.** It names goal, inputs, interface, write area and checks. Make small decisions inside it yourself and list them in the report.
- **Ask when a wrong guess would cost more than the answer.** Look in the named pages first. Collect open questions into one message, each with your proposal, so that a "yes" is enough. Carry on with whatever does not depend on the answer.
- **Write to the one who needs it**, using the address in the roster. Deliver results and answer questions directly. No messages to all, no thanks, no "received", no progress reports nobody asked for.
- **Put content into files.** The message names path, version, what changed for the recipient and what they must do, in a few sentences. Do not paste files or logs.
- **Free to agree among yourselves:** questions, advice, existing results and contributions that the assignments already cover.
- **The Game Director decides first** about additional work, another agent's write area, a changed interface, format, budget, priority or goal, and any conflict two messages did not settle. Send one request: what, why, effort, files touched, your proposal. Wait for the decision; silence is not approval, and nobody approves their own request.
- **Report once, at the end:** result and location, checks with their outcome, own decisions, what is unproven, what was missing in the assignment. About 200 words; details go into a file. A blocker is reported at once.

If agents cannot reach each other, the Game Director relays the message and names the sender. Never invent an exchange that did not happen.

## What costs money

Every agent pays its start: instructions, tools and project pages before the first useful step. After that, every message and every tool call makes the recipient process its context again. So the number of agents and round trips weighs more than the length of a guide. Quality comes from a good assignment and an independent check, not from conversation.

- **Smallest team that works.** One agent for a connected change, one more to check it where a mistake is expensive, and always one for new content ([check by someone else](independent-check.md), which says how to [bundle pieces](independent-check.md#how-closely-three-efforts)). Another agent only for a part that can be finished and tested separately. Small corrections travel with a neighboring task or stay with the Game Director.
- **Agree before the start.** Settle what two agents share, such as names, events, units and one sample file, in one place and give both the link. An interface found late is the most common reason for long exchanges.
- **Keep the Game Director's context small.** Leave broad searches and long logs to a cheap agent that returns the answer with its location. Read reports, differences and pictures first, and whole files only for a reason. Do not repeat an agent's work, and do not poll for progress.
- **Follow-up to the same agent, new subject to a new agent.** For a correction the existing one knows the files. A new subject in an old, long context costs more than a fresh start. End agents that are no longer needed.
- **Batch.** Send all findings of a check together. If a correction fails, the second try needs a changed assignment, model or owner; after [two failed corrections](independent-check.md#two-failed-corrections) of the same fault ask the user.
- **Do not save on the independent check.** [Check by someone else](independent-check.md) says what needs it, who does it and when. Risky code is checked by its tests.
- **Delegated approval** saves messages only when many similar requests are expected, for example material variants. Then name the specialist, the kind of work and the limit in the roster.
- **Budget.** Agree with the user on a limit or a stopping point for larger work. At each milestone compare what was spent with what became playable. If the limit comes close, finish and secure the current part before starting another.

## Run the team

The roster has one line per agent: address, assignment, write area, whom it delivers to. Some agent programs only make agents reachable that got a name when they were started, so name those that shall talk. Give it only to agents that depend on each other.

For open requests keep owner, decision and next step in the current context; no log for routine questions. If agents wait for each other, decide with a sample or reassign the work. A result counts as accepted when its check has passed, not when it was delivered. Name what is unresolved before closing.

## Choose model and effort

The worker runs on the cheapest model that does the task reliably. Choose the model and its effort (how long it thinks) together. Names belong into the game's `.gamefactory/settings.md`, per agent program. Without an entry choose by this table from what is available. It is a starting point, not a measurement. *Cheapest*, *middle* and *strongest* mean the classes of the provider in use.

| Task | Model | Effort |
|---|---|---|
| Fetch, search, rename, pass a finished prompt to an image tool | cheapest | low |
| Clear assignment: prop, text, small script | cheapest or middle | medium |
| Demanding assignment such as network code | middle | high |
| Model a detailed 3D object seen up close, such as a vehicle, character or handheld prop | strongest | medium |
| Brief check of finished pictures or results | middle or strongest | low to medium |
| Security, stubborn fault, one hard decision | strongest | medium to high |

- After a failed result, improve the assignment first. If it was right, go up one step: more effort, then the stronger model, and only for the part that failed. Long thinking costs tokens too.
- The highest levels need a reason.
- Check more thoroughly where a mistake is expensive: security, saves, shared interfaces.
- If effort or model cannot be set, use the default and say so.

## The Game Director's level

The Game Director runs longest and its context is processed again at every step, so its level decides much of the cost.

| Task | Model | Effort |
|---|---|---|
| Small correction, one asset, a question | middle | low to medium |
| Task or milestone with an agreed concept | middle | medium |
| New concept, large rework | middle | high, then one [attack on the rules](concept.md#attack-the-rules) by the strongest class at medium effort |

- A Game Director on the middle class hands single hard decisions to one agent of the strongest class, with the question, the facts and the options, instead of running everything on it.
- **Too high:** the strongest class for work whose concept is agreed, the strongest at high effort for a new concept, or any effort above high. **Too low:** the cheapest class for a task with several parts, or low effort for a new concept.
- **No mismatch:** the middle class with one effort step more or less, and the strongest class at low or medium effort for a new concept or a large rework.
- In a small blind comparison of concepts, the middle class at high effort and the strongest at medium came out level; more effort on the strongest did not show a gain.
