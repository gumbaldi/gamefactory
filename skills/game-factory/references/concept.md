# From vision to roadmap

Use the [template](concept-template.md) when a game starts or changes size or direction. Return a read-only proposal directly. Update the existing plan when authorized. For a small change skip the template and clarify only material ambiguity.

## Clarify the direction

Read the request, existing decisions and relevant game evidence first. A clear, bounded task can proceed directly. For a new game, major addition or rework, check the following privately. Use only the relevant parts for a feature.

- Who is playing, in which moment, and why change it? What would they do or feel differently? What would the user recognize as success?
- Which example captures the intent? Which plausible result would disappoint them? What must stay, what can give way, and what is out of scope?
- What fits the device and [project budget](team.md#project-budget)? Which choices has the user kept or delegated?

When the goal is ambiguous, ask for a real or imagined moment. What happens today and what should happen instead? Let the answer guide the next question. If goals conflict, explain the trade-off and recommend a choice. Stop when further answers would leave the plan unchanged. Decide routine details yourself.

**Close the interview** in the user's language with a few sentences about the desired experience, a concrete sign of success and the boundary you will protect. Flag consequential assumptions. If corrected, restate the change and revise affected work only. If questions are unwelcome or unanswered, offer a provisional direction and continue only authorized work useful either way.

## Show the direction

For a new game, major addition or rework, give the user one short preview even if the original request was complete. Aim for a sentence each.

- **Goal.** Lead with the summary above. Include what must stay.
- **Scope.** Sketch essential features in play order, how much to try before committing, what comes first and what can wait or is excluded.
- **Effort.** Say whether it [fits the budget](team.md#can-this-project-fit-the-budget), the rough range in weeks and, if it does not, which smaller version you recommend.
- **Sample.** Link directly to useful existing examples, such as an image for color or a clip for sound. Say what to judge and what is provisional. With no suitable material, walk through one proposed moment in words.
- **Decision.** Ask about a concrete consequence the user can picture, hear or try. For example, “Should the warning leave time to turn back or only to brace?” Say what the answer would start. Skip settled or delegated choices.

Keep the detailed concept, tasks and [quality page](independent-check.md#the-level-what-counts-as-good-enough) available separately. Combine direction and quality confirmation where possible. An accepted sample covers only what it demonstrated. Hold dependent production, expensive commitments and irreversible steps until the user confirms the direction. Honor existing approvals.

Only make new samples within permission and budget. Use a playable sketch when feel or timing could change the decision and cheaper examples cannot settle it. Count setup, creation, checks and handoff against the agreed limit. If cost or permission is uncertain, propose the smallest test and estimate its cost. A planning request alone authorizes no production.

## The start check

Once per new game or major rework, work through this in detail. It takes one conversation, and everything later is measured against it. Never load it for routine work.

1. **Ask about the person first.** Take the questions from [Clarify the direction](#clarify-the-direction) and the [budget](team.md#can-this-project-fit-the-budget). Include whether you may [save finished work](documentation.md#save-a-recovery-point) without asking each time. Ask in the user's language, a few at a time, with a recommendation for each. If there is something to see or hear, use [a page with options](decisions.md).
   - What do you want from this project: a finished game for others, something to play with friends, learning, trying an idea?
   - What should players feel, do and tell others afterwards?
   - Which games come close, and what should be different here?
   - What must be in it? What must it never become?
   - Which subscriptions, how much of them, which money, until when? How often can you play?
   - Which decisions do you want to make yourself? What may the Director decide alone?
2. **Work through the [21 points](#concept-checklist)** and [their pairs](#check-the-points-in-pairs) yourself. Decide what follows from the answers. Ask only what changes the game.
3. **Write the promises.** Turn goals and answers into about eight to fifteen statements that can later turn out true or false. Cover the experience, the player, what must be in it, what it must not become, the story if there is one, the look, the riskiest technique, the target device, scope, budget and date. Say for each how it will be seen and whether it is **fixed** (only the user changes it) or **open to change** by the Director. “Good atmosphere” cannot be checked. “A new player wants to know who switched the light off” can.
4. **Save it** in the game with the [template](concept-template.md) and link it from the project's status page. Show the user the short version and get their yes.

### Compare with the promises

At every milestone, after a play session with new directions and at a [progress check](../WORKFLOW.md#progress-and-cost) hold the current game against each promise. Play for it, do not answer from memory.

| Finding | Do |
|---|---|
| **Holds** | Note the date and what showed it |
| **At risk or missed** and the goal is still right | Steer back yourself. Put the work that restores it before new content. If the budget cannot pay for it, offer the user ways out |
| **The vision has moved,** seen in the user's words, their praise or what turned out to be fun | Say what changed and what it means for scope and existing work. Offer the new wording for a nod. Then replace the old promise openly, with date and reason |
| **Nothing works toward it** | Plan it now or propose to drop it |

Also ask the other way round: what is in the game or the plan that serves none of the promises? Cut it or say why it stays. Tell the user the result in a few sentences at the next [course check](#course-check-with-the-user).

## Choose the situation

| Situation | First step | Write | Leave out |
|---|---|---|---|
| New game from an idea | Vision | The whole document | The look at an existing game |
| Prototype, experiment or jam | Name the one question and the time limit | Short vision, checklist in grouped rows, one test, one to three milestones; in a jam, its rules (deadline, allowed assets, how to submit) and an early trial submission | Sample in final quality, release beyond the submission, anything the question does not need |
| Large addition to a working game | Play the part it touches | What the addition serves, the points it changes, its risks and milestones | A new vision: check the addition against the existing one |
| Rework of an existing or unfinished game | Honest look | The whole document, with what stays | Features for their own sake |
| Taking over an unknown project | Build and start it, then the honest look | What is there, what was intended (from files), open points, first milestone: a safe change and its check | New features until the user has set the direction |
| Port to another device or engine | Run the original and list what it does | What must stay equal, what may change; input, screen, performance, saves, store rules; a test on the target first | Redesign, unless the target forces it |
| Finishing and release | Play from a fresh start to the end | What is missing to ship, what gets cut, release and support | New ideas: they go to the later list |

If two fit, take the one with the wider scope. Add to an existing concept or plan in its own form instead of writing a second one.

## Honest look at an existing game

Do this before vision and concept. Play it from the normal start as a new player would. If you cannot run it, say so and ask the user or a tester to report. Note with evidence:

- what works and **stays**,
- what is weak, and what the player notices,
- what blocks further work (does not build, no way to test, missing sources or rights).

What the code intends and what a player experiences are separate findings. A cause you have not observed is a guess: mark it and test it. If players already stop or complain, first find where and why, from reports or by watching one or two. For a rework, say for each existing part: keep, change or cut.

## Vision

Half a page, before any feature list. For an open core loop [explore player actions](design.md#explore-player-actions) within the agreed effort. Once the genre is clear, read its [genre card](design-library/index.md#genre-cards), and for a mix of genres also [Mixing genres](design-library/mixing-genres.md). Purchases inside the game are not planned unless the owner asks for them explicitly; then the concept says so.

- **Experience** in one sentence: what the player does and feels.
- **For whom**, on what occasion.
- **Why this game:** its unique points. Compare each with similar games you actually know or have looked at; otherwise write "not compared". A project for fun or learning needs no market claim.
- **Three to five guiding principles.** Each settles a real dispute ("short turns over deep systems"). "Fun" settles nothing.
- **What the game is not.**
- **Mood and look** in a few references, and what is taken from each.
- **What matters most to the user** (a fun project, learning, release, income) and how success will be recognized.
- **What the user decides personally.**

## Concept checklist

Give every point a state: **decided**, **open until** a named milestone, or **not needed** because of a stated reason. Skip none silently; points with the same reason may share a line. Read a linked guide only when its point is open or risky.

| Point | Question | If forgotten | Deeper |
|---|---|---|---|
| **Experience** | | | |
| 1 Core loop | What does the player do again and again, and why once more? | Features without a game | [design](design.md#game-mechanics) |
| 2 Goals and progress | What is the player working toward, and what changes on the way? | Players drift off | [progression](progression.md) |
| 3 Difficulty | How does it grow, what does failure cost, who may ease it? | Walls or boredom | [design](design.md#encounter-design) |
| 4 Story | How much is there, and how does it reach the player? | Late rewrites, unpayable scenes, a story nobody follows | [story](story.md), [check](story-check.md) |
| 5 First minutes and session | What happens in the first minutes? How long is a session, where can one stop? | Players leave before the good part | [design](design.md#level-design) |
| **Presentation** | | | |
| 6 Look | Which style can be produced for all content and runs on the weakest device? | Too heavy, too costly or needlessly plain | [art](art.md), [style and budgets](budgets.md#a-style-is-a-budget-decision) |
| 7 Sound | What must be heard to play, what sets the mood, who makes it? | Silent or mismatched game | [audio](audio-production.md) |
| 8 UI and readability | What must be readable at a glance, on the smallest screen? | Players cannot see what happens | [interaction](interaction.md) |
| 9 Accessibility and languages | Which barriers are removed, which languages, how are texts stored? | Excluded players, texts fixed in pictures or code | [interaction](interaction.md) |
| **Technology** | | | |
| 10 Devices and input | Which devices and controls, which is the weakest? | Controls redesigned late | [interaction](interaction.md) |
| 11 Engine and pipeline | Does the engine fit, and how does content get from tool to game? | Work that cannot be imported or repeated | [engine choice](engine-choice.md), [engine](engine.md) |
| 12 Performance budgets | What are the limits, and where is there room to spare? | Stutter, long loading, or unused room | [budgets](budgets.md) |
| 13 Saves | What is kept, when, and what happens after an update? | Lost progress | [saves](agents-and-saves.md#restore-a-consistent-world) |
| 14 Online | Does anything go over a network? Who decides the state, who pays the server? | A rebuild of the simulation | [network](network.md) |
| **Production** | | | |
| 15 Content amount | How many of each kind, how is one made, how long does one take? | A game that never gets finished | [art](art.md) |
| 16 Level size and structure | How large, in what order, filled with what? | Large empty spaces or repetition | [design](design.md#level-design) |
| 17 Tests with people | Who plays it, when, and what is watched? | Only its makers understand it | [research](production.md#games-user-research), [bots](playtesting.md) |
| 18 Rights | May we use every asset, font, name and service this way? | Removal or no release | [release](production.md#asset-management-and-release) |
| 19 Release and support | Where does it appear, under which rules, who fixes it afterwards? | Rejected or abandoned release | [release](production.md#asset-management-and-release) |
| 20 Time, money, tokens | How much of each is there, and what happens when it runs out? | Work stops halfway | [producer](production.md#producer-and-project-management) |
| 21 Operation and security | Where does it run, who patches it and how fast, how does it come back after a failure? No server part: not needed, but engine and libraries still get fixes. | Open holes, lost data, a game nobody can update | [operations](operations.md) |

## Check the points in pairs

Each point can look fine alone. Check at least these pairs and write down every conflict with its choice:

- Unique points and scope: can the thing that sets the game apart be built with point 20?
- Look and engine, devices and budgets (6, 10, 11, 12).
- Content amount and level size against each other and against time (15, 16, 20).
- Online against simulation, saves and running costs (14, 1, 13, 20).
- Session length against goals and save points (5, 2, 13).
- Goals, story and level design (2, 4, 16). Can players act on what they learn, even if they skip optional scenes? What needs to happen earlier?
- Story against languages, sound and content amount (4, 9, 7, 15).
- Devices and input against core loop and UI (10, 1, 8).
- Operation against online, saves, support and budget: every server part must be paid and patched (21, 14, 13, 19, 20).

## Riskiest assumptions

Name at most three things that would sink the plan if false. **"Is it fun?"** (for a rework: does the change remove the weakness?) is one until people have played and shown it. For each, choose the cheapest test that could prove it wrong: a paper round, a prototype with placeholder shapes, a stress scene, one asset through the whole pipeline. Before testing, write what counts as **keep**, **change** or **stop**. Watch a person who was not told how to play; your own run shows only that it works. These tests are the first milestones. A failed test leads back to the concept or ends the project. Stopping in time is a result.

## One part in final quality

Sometimes a rough build already answers the question about the controls and leaves the game's identity in doubt. If the player loves the movement but keeps missing the sense of scale, another ten rooms may repeat the same mistake. A short approach to one landmark, played at normal speed with the same camera before and after, can reveal whether framing, light or sound gives it weight. Try that while the layout is still cheap to change. The rest can stay rough.

Before content is produced in series, make one small part as it shall ship (look, sound, controls, one stretch of play) on the weakest device. Show it to the user once, as one bundle to play, and [take the direction from what they say](player-feedback.md#from-remarks-to-direction). After that the series runs [without approval of single pieces](player-feedback.md#what-reaches-the-user). Take the time it cost and correct the amounts in points 15, 16 and 20. Prototypes and jams skip this.

## Roadmap

[Plan the game in play order](production.md#plan-the-game-in-play-order). Extend one shared development build through the whole journey with rough layouts and existing assets. Test critical assumptions early. After the routes work, [prove the final quality](#one-part-in-final-quality) before producing assets in series. Tune the complete game before release. Keep distant milestones rough.

Give each milestone a vision point, a **playable or visible** result, dependencies, acceptance, rough effort (marked as a guess) and **what is cut first**.

The roadmap says what a milestone needs. Break only the next one into work packages, in the project's own planning or task system, each with its [roles](roles.md). Use those IDs for [pending tasks and checks](../QUEUE.md#what-earns-a-row). Keep no second task list here.

## Along the way

- A new idea is checked against vision and scope. By default it goes to the **later** list.
- After each milestone look back briefly: what did we learn, what changes, what is cut, did the scope grow? Update states, risks and roadmap. Then do the course check.
- Record decisions with date and reason. Replace a decision openly instead of rewriting it.

## Attack the rules

For a new concept or a new core rule, before anything is built on it: give the rules, without your reasons, to one agent that did not write them. Its task is to break them by playing one round through on paper, and to report only holes with an example:

- an action or order that always wins, or that makes another part of the game unnecessary
- a state that cannot be solved or left, or a promise the rules do not keep when the player interferes
- a number that does not add up, such as time, cost or distance

A qualified [brief checker](independent-check.md#assignment-for-the-checker) can do both checks on the same version. Send only the rules first. Save the free description, then run the paper round before sharing the full brief and its intent. Resolve issues and recheck changed rules before building. Use a different fresh checker for the result.

## Course check with the user

Finished packages and passing tests show that something was built, not that it is the game the user wants. Only the user can say that, and early is cheap.

- **When:** at the end of a milestone, before an expensive series or a step that is hard to undo, and when much was built since the user last tried something. Skip it for small tasks. Do not add meetings in between.
- **How:** give the user a build that starts easily and can be played through, or an excerpt, for five to ten minutes. A [rough build](player-feedback.md#rough-or-final) is fine. Put the experience sentence of the vision next to it. Name what is unfinished, but do not explain away weaknesses.
- **Three questions:** Is this still the game you wanted? What bothers you most? What can we leave out? Add in one sentence where the [budget](team.md#can-this-project-fit-the-budget) stands.
- **Before it:** [compare the game with the promises](#compare-with-the-promises) and bring the result, with your proposal where one no longer holds.
- **Result:** go on, change course or stop. Write one line with date and reason into the decisions and adjust the roadmap. If the vision itself changed, change it openly.

If the user does not answer, continue only with work that stays useful either way. An agent's own review does not replace this check.

## Keep it small

For a small game: at most one page for vision and concept, one for the checklist. Risks, roadmap and lists follow, as short. A prototype or jam fits on one page altogether: experience, audience, one or two principles, the checklist in grouped rows, one test, the milestones. Leave out unique points, comparisons, later releases and support unless the question is about them. Leave out any heading you have nothing real to say under.

The document lives in the game repository, in English ([language rule](documentation.md#language)), where the project keeps its plans, otherwise in the [tracked project documentation](documentation.md#verify-a-shared-handoff).

---

Ideas partly adapted from [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) (`game-docs`, `prototype-fast`, Apache-2.0) and from the source `donchitos-game-studios` (MIT) in the repository's `sources.json`.
