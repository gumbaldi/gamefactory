# Playable drama and nonlinear storytelling

Before a story goes into production, run the [story check](story-check.md): does it hold together, and does a new player understand it?

Start with the difficult action the player will take. Describe what each person wants from the other and what they risk if the player walks away. A scene earns its time when the player can act differently afterward, interpret an earlier action differently, or anticipate a new cost.

## Build a character through play

- Give the character a desire, a protective habit, and a situation in which that habit hurts someone. Choose a repeated **action** that can reveal change. A pilot always checks a trainee's work, takes over during a storm, then must decide whether to let the trainee land.
- Stage a counterexample to the character's belief before asking for change. Show the trainee spotting something the pilot missed. Let refusal produce a coherent continuation too. An arc can end in failure or renewed commitment.
- Write the emotional turn as a change of tactic. A character might instruct, bargain, then entrust. Give two speakers the same practical goal but different ways to ask. Cover their names and check whether vocabulary, pauses and what they avoid saying still distinguish them.
- Budget quiet time between the revelation and the decision. In a moving scene, put the clue where players already look. Test what they can perceive if they sprint, miss the line or approach from the other direction.

## Work a reversal into three playable beats

Use one room, one exit and two recorded lines for this example. A signal keeper wants to regain command after a blackout. Their habit is to lock out the apprentice whenever a warning sounds.

| Beat | Action and staging | What changes |
|---|---|---|
| Set up an expectation | The player can inspect a trip log and must approach the apprentice at the open breaker. The keeper's old lock hangs within reach. | An open circuit looks like negligence. The log shows that closing it would have flooded the lower deck. |
| Change its meaning | The apprentice offers the lock. Let the player inspect the log here too. A cutaway shows the flooded cable trench if the log is still unread. | The apprentice deliberately broke procedure to save the crew. With early evidence, tension shifts to whether the keeper will admit it. With late evidence, the apparent mistake becomes a rescue. |
| Pay for a choice | **Take sole control** wins the command seal and leaves one person to reset both panels. **Share the keys** costs the seal and gains help with the second panel. | Both routes open the same exit. At the next alarm the second panel is staffed only on the shared route. |

Give the player a reason to value the seal before the choice. Show the staffing consequence even if the player never opens the journal. If the second panel requires two people, provide a tested solo route. Budget the callback as part of the choice.

| ID | Trigger and purpose | Spoken line | Direction and fallback |
|---|---|---|---|
| KEEPER_LOCK | First approach, reclaim control | “Hand me the lock.” | Clipped, stress *me*. A reaching hand carries the demand if interrupted. |
| APPRENTICE_KEY | Offer, force a decision | “Which key?” | A beat before *key*. Show both keys beside the panel. Keep both options available on skip. |

Avoid forcing the same surprise twice. If the evidence is already known, replace the explanatory cutaway with a reaction. If the cutaway is skipped, leave a persistent route to the evidence and ensure the cost of each action stays legible. Record what the scene presented separately from what a person understood.

## Choose a structure and contain the writing cost

| Need | Structure | Failure to look for |
|---|---|---|
| One decision permanently changes available actions | Split the route and budget distinct playable content up to the next shared condition | A later scene assumes an absent companion |
| Most content can be shared | Rejoin at a common task, retain the decision and spend it on a later affordance or reaction | A merge resets the decision or promises a difference that never appears |
| Short scenes can occur in many orders | Give each scene prerequisites, effects, repeat policy and priority. Reserve a way to trigger required beats | A repeatable ambient line keeps winning over the next mandatory scene |

For optional scenes, filter by eligibility first. Prefer overdue required beats, then context-specific reactions, then ambience. Resolve ties consistently for replay. If nothing qualifies, expose the next reachable action or a deliberate ending. Draw a dependency arrow from every required fact to a reachable source. Remove an optional source and walk the route again. See [Emily Short on storylets](https://emshort.blog/2019/11/29/storylets-you-want-them/) (read 2026-12-24).

## Preserve meaning across skips and saves

Use the project's smallest state representation that distinguishes future outcomes. For the example, track the world fact (circuit unsafe), each witness's knowledge, evidence presented to the player, approach completed, decision (pending, sole, shared) and whether the alarm callback ran. A journal entry can tell the player a fact without informing a witness.

1. For each transition write the precondition, authoritative change, visible acknowledgment and replay behavior. Let Programming commit the decision and its durable effects together. Trigger presentation from that result. A repeated event must not grant a second seal.
2. Skipping presentation advances to the next interactive boundary. Preserve mandatory world changes. Leave pending choices unresolved and avoid marking unheard dialogue as heard. If interruption abandons the scene, specify which boundary is safe to resume.
3. Save the narrative cursor and game state at a consistent boundary. On restore, rebuild the available actions from the saved choice and facts. For ink use the [writing guide](https://github.com/inkle/ink/blob/master/Documentation/WritingWithInk.md) for knots and gathers and the [runtime guide](https://github.com/inkle/ink/blob/master/Documentation/RunningYourInk.md) for story state. A story snapshot alone cannot restore host inventory.
4. Cross early, late and missed log with both choices. Skip before the reveal, restore at the choice, then restore again just after committing. Check available choices, seal count, helper presence, exit, next alarm and returned controls. Force a duplicate callback. For larger sets, [explore reachable states](playtesting.md#explore-a-small-model).

Hand off a short beat table, line IDs with performance and interruption notes, changed state, shared and divergent content, and the shortest route to a contradiction. Ask a fresh player “What did you expect to lose?” and “What made you change your mind?” before explaining the intended reversal. Keep actual responses separate from design predictions.

## Humor and allusions

Nonsense is welcome when it follows rules the player can learn. Go through the jokes and rework only those that fail one of these points, with one better line or a cut.

- **Prepared.** The listener knows the person, the rule or the expectation that the joke breaks. A punch line about someone nobody has met falls flat.
- **Specific.** It fits this person in this situation. If any other character could say it anywhere, it is filler.
- **Short, with the surprise at the end.** No explanation afterwards.
- **Taken seriously.** Absurd events work better when the people in them behave consistently.
- **Growing.** A running joke changes or escalates each time and stops before it wears out.
- **Playable.** The best place is something the player causes, sees coming or can try. Lines that repeat need variants and a pause.
- **Not in the way.** A joke never hides a needed fact or an instruction.

An allusion must work for players who do not recognize it: the scene has its own purpose and its own joke. Those who do recognize it get a bonus. A story that follows a list of references instead of a cause needs [its chain tested](story-check.md#4-test-the-chain). Use own names and designs; how close they may come to the original is the owner's decision and can be a legal question. Do not remove a tribute without asking the owner.

**Writing jokes as an agent.** Language models tend to repeat familiar jokes and to explain convincingly why a weak one is funny ([study of an older model, 2023](https://aclanthology.org/2023.wassa-1.29), read 2026-12-24). So start from the contradiction in the person or situation, not from a pun. Write several clearly different versions, drop the first obvious ones, read them aloud in the scene, keep one or none. Few good jokes beat a constant stream. Never report that something *is* funny; say why it could work and who still has to laugh.

## Write the words

Write directly in the game's language. Always [edit player text](#edit-player-text). A label or ordinary exchange needs no genre guide. Before writing, use the guides below that apply to the task. Read the installed version or check the linked source and licence. Do not copy guides into the repository. Install only with consent. This guide and the project's rules take priority.

- **Spoken and written.** Put spoken words where the speaker is seen or heard: a balloon or a subtitle with a name. Keep captions for place, time and narration. Check that each picture shows what its words claim.
- **Comedy.** [Comedy craft](https://github.com/danjdewhurst/story-skills/blob/main/skills/genre-craft/references/comedy.md): escalation by complication, planted reversals, running gags that change. Timing within a sentence: [line editing](https://github.com/danjdewhurst/story-skills/blob/main/skills/line-editing/SKILL.md). Written for prose books; skip its command-line bookkeeping.
- **Comic pages.** [comic-builder](https://github.com/MgtyQUINN/comic-builder): page rhythm and word limits per balloon and page. Use its script step; its picture production has its own rules.
- **Narrative issues with space, repetition or voice.** [Game narrative craft](https://github.com/LocalGore/Game-Narrative-Skills/blob/main/plugin/skills/game-narrative-craft/SKILL.md): space per text surface, repeated lines, one voice per character. It states no licence, so only read and link it.

## Edit player text

**Required for all new or revised text players see or hear, including short UI labels.** Before showing it to the user, run the edit pass for each text language in `.gamefactory/settings.md`. Use [humanizer-de](https://github.com/marmbiz/humanizer-de) for German, [humanizer](https://github.com/blader/humanizer) for English and a language-specific guide for other languages.

Load the installed guide first. [Fetch the English guide](tools.md#outside-guides) with the Gamefactory setup. For another language read the linked source and licence and propose it to the user before installing. If the pass is impossible, read the text aloud and disclose the gap at handover.

Preserve meaning, names, facts, jokes and placeholders. Check labels against the action, terminology and available space. Read dialogue aloud in the scene after editing. In documents preserve identifiers, commands, acceptance criteria and the force of requirements. Never run a prose edit over machine-readable files.
