# Check by someone else and handover note

Whoever made a piece knows what it is meant to show and reads that into it. So a picture, scene or rule can look right to its maker and still make no sense to a player, or be clearly weaker than this game needs. This page says who else looks at it, when, against what, and what the user is told.

A **piece** is one thing you can judge by itself, such as a picture, a menu, a scene, a line of dialogue, a level or a rule. The Game Director [checks coverage](acceptance.md#verify-playable-coverage) beyond the pieces supplied. A scene verdict cannot clear its contents or their other placements.

## Who and when

| What was made | Who checks | When |
|---|---|---|
| New content or a series that players see, hear or have to understand, also a single new picture or menu | Someone who did not make it: a second agent or a person. The Game Director does not count for own work. | Before the user sees it as a result |
| A brief or script that something will be produced from: picture prompt, scene plan, level plan, work packages with levels or scenes, script | The same kind of checker, with the [questions for a description](#check-a-description-before-it-is-produced) | Before anything is produced from it |
| A [rough section](player-feedback.md#rough-or-final) for the player's next session. The first two rows apply once it becomes final work | The Game Director for start, route, progress and crashes. The player for everything else | Before the session |
| A small correction: content and meaning stay as they were, such as a typo, a shifted label or a color value | The Game Director, who notes that | Before handover |

This holds on every path, also for a small task without a team. Without a required brief review, pause dependent production and return the brief for review. Continue unrelated work. One checker takes many pieces, so hand them over together, finished, in [bundles](#how-closely-three-efforts). Use tests for code and review any new player-facing behavior it creates.

Three cases have their own detailed procedure; follow it:

- **Story:** the reader goes [station by station without the plans](story-check.md#2-read-it-blind).
- **Level or scene, planned or built:** the checker also gets [level design](design.md#level-design) with [scenes along a route](design.md#scenes-along-a-route) and, with enemies, [encounter design](design.md#encounter-design), and recalculates times and distances. For a room of a point-and-click adventure it also gets [the stage picture of a room](design-library/stage-picture.md) and [replies to wrong tries](design-library/wrong-tries.md). *Level* means every unit of play, also a region, round, chapter, era or puzzle; routes, times and distances count only where there are places to walk through. In a package plan it also reports each package whose [roles](roles.md) are missing or do not fit the work. A missing entry is filled in before that package starts.
- **3D object:** the [reviewer in the handover](reference-art.md#handover).

## The level: what counts as good enough

Each game has a short **quality page**. It says what counts as good enough for this game, what is intended and what is a defect. [Write the quality page](quality-page.md) has the template.

- **Who:** the Game Director drafts it from the user's wish and reference works. The user confirms it once, and again when the style changes. Ask it together with the other questions about direction, not piece by piece.
- **New game:** draft it before the first content.
- **Existing game without the page:** draft it before the next new content, from the look and the statements that exist. A small correction needs no page and no question. Reuse earlier evidence only for matching requirements, versions and uses. A new quality target counts as a changed input.
- **No answer yet:** use the draft for permitted checks and reversible work that holds across the open choices. Mark the level **unconfirmed**. Keep work that depends on an [open direction](concept.md#show-the-direction) on hold.
- **Where:** Use the game’s [tracked project documentation](documentation.md#verify-a-shared-handoff) and link the quality criteria from the existing project index. Makers and checkers get the sections of their areas, not the whole page.

## How closely: three efforts

Someone else checks every new piece. The effort only says how closely.

| Effort | Which pieces | How |
|---|---|---|
| **Important** | main characters, style samples, story pictures, whatever the user is to approve | one by one and closely |
| **Series** | many pieces of one kind | one shared description and one sample first; the series starts after the sample has passed, and is then checked in a bundle |
| **Small** | such as crates, icons, footsteps | they wait and go together through a short check: one assignment, one line per piece, same order and same reasons to go back |

A bundle is checked before the user sees any of its pieces as a result. Until then they count as **unchecked**. A small piece is new content; it is not the small correction of the table above.

A series of small pieces follows both rows. For example, a batch has one main character, twelve crates and ten sounds. The character is checked alone and closely. The crates share one description; one crate passes first, then the others are made. Crates and sounds are checked together at the end, and are unchecked until then.

## Order

Distinguish three claims. **Independent** means the checker did not make the work. **Blind** means they have no prior explanation, intended answer or suspected faults. **Qualified** means they can apply the relevant methods and inspect the evidence. Verify context inheritance and access before launch. A new name alone proves none of these. If messages cannot be staged to the same worker, preserve the free response and pass it to a separate informed specialist. Label both contributions. Follow mandatory project instructions even if they reveal context.

**Only inherited contexts available?** Seek a fresh person or independent session for the free response. For useful technical checks you can send an independent informed checker only the [second message](#assignment-for-the-checker). Include the piece, access instructions, mandatory rules and limits. Flag prior exposure and ask for verifiable findings. An informed pass alone cannot clear the brief for production or the result for acceptance. Keep the missing review open. Continue unrelated work.

1. Give the checker only the piece, as the player gets it and next to its neighbours: the picture at full size and among the pictures around it, the object in its scene, the line in its conversation. No script, no plan, no quality page, no explanation. Whoever checks a result has not read its description before, so it is not the agent or person who checked the brief.
2. Ask first for a free description: what is there, what happens, what would you do now? Do not add a tick list or area questions; the checker then looks only for what is listed.
3. Then give the script or description and go through it point by point: which point is missing in the piece or differs? Also ask where the piece contradicts itself. A brief is compared this way with the script or background it comes from. For people, objects and places, check how they work in the game's world, even where the piece follows the brief exactly.
   - Can a player tell what each thing is and what it is for?
   - Who uses it? Follow that person step by step. How do they get there, get on or in, pass through, use it and leave? Can they do so safely where they need to?
   - Would it be in this spot, on this side, at this time? Can each person be here, and why are they here?
4. Last give the sections of the quality page for the piece's areas and “Fits together”. Each entry is answered with **met**, **not met** or **cannot be judged**, and with the place.

**Sound:** verify listening access. A cue sheet and measured values establish timing and levels only. Name who actually listened and in what mix. Leave audible qualities open without listening. Preserve any requirement for human approval.

### Test the premise

Would this serve the player even if the brief were followed exactly? After the free response, look for [untested assumptions](design-checks.md#look-for-blind-spots) and [evidence of the outcome](testing.md#verify-an-action). Trace one likely failure through the source and its consequence. Use the matching [role sections](roles.md#testing-and-analysis) after the free response. Choose checks that can disprove the claim:

- Story or dialogue: for a secret or payoff, trace who witnessed what, when each person could know it and what remains after a skip. Check the later payoff after a local edit.
- Scene or rule: try the shortest route, an alternative, an interruption and an older save where relevant. Recompute the time available using actual movement and recorded durations.
- Picture or model: inspect individual images at full size, then the actual view. Check use, scale, support and contact against the reference. Framing can hide wrong dimensions.
- Controls or feedback: try a second supported input, competing cues and recovery. Check intelligibility in the busiest mix.

## Check a description before it is produced

A wrong [description](descriptions.md) is cheaper to mend than what was made from it. Check it in the [order](#order) above: free first (what would come out of this text?), then against the script, then against the quality page. Add to the second part of the assignment:

> Describe any conflict with the script, the quality page or another instruction. Can this happen here and now? For visual work check the space, people, hands and objects and the main point of attention. For scripted behavior trace the input, state change and later effect. Try a case that should behave differently. Quote the source of each fault.

For a package plan [compare the required set with assigned work](acceptance.md#plan-the-coverage) and trace the player action to its later effect. Flag missing disciplines, unavailable inputs, unprotected decisions or an acceptance test that a broken result could pass. Require the missing source or decision before dependent work.

Before clearing a brief, revisit each conflict from the first reading. Point to the change that resolves it or the evidence that the situation works as intended. A revised prompt can fix framing while leaving an impossible action intact. Hold dependent production for unresolved conflicts. Replace the faulty wording and recheck it. For a series check the shared part once with all differences. A preference for different wording alone is taste.

## Severe faults

A fault is **severe** when a player would notice it and it breaks sense, use or progress:

- something is impossible or contradicts itself
- a place, object or person cannot serve its purpose or cannot be where it is, unless the game explains this or explicitly makes it intentional
- a person knows what they cannot know
- a needed thing is never introduced
- words and picture disagree
- a step or control cannot be used
- a rule can be won or broken trivially

Report small slips and preferences. Return a rough finish or small slip when it falls [below the agreed level](#below-the-level). When no requirement is at risk, keep [minor defects as follow-ups](../QUEUE.md#decide-what-blocks-acceptance) and leave cosmetic polish for the [final pass on the whole game](../WORKFLOW.md#production-priorities). Taste never sends the piece back.

## Below the level

A piece is **below the level** when it misses an entry of the quality page. The finding needs both:

- a place that can be seen or heard (in a brief or script: the sentence), and
- the entry it misses.

Missing criteria do not turn a broken promise or a [severe fault](#severe-faults) into taste. Check the effect against the brief, approved reference and player action. Keep uncertain impact [open for verification](../QUEUE.md#decide-what-blocks-acceptance). A preference with no missed obligation stays advisory.

How small the miss looks does not matter. Neither does it matter that the piece is called a sample or a placeholder. An agreed provisional property goes next to the question, such as "The face is a placeholder. Please judge only the size." This changes the criterion for that property. Every accessible use still needs [inspection](acceptance.md#verify-playable-coverage).

For example, the page says "P1: drawn edges are crisp". A wall texture is soft, so it goes back without asking the user. In a game whose page asks for soft, painted surfaces, the same softness passes.

## Send it back

A severe fault and a finding below the level go back and are fixed **before the user sees the piece**, also when the Game Director disagrees. [Group corrections for the same playable moment](../QUEUE.md#finish-the-review). Then repeat the failing case on the corrected version and check an affected neighbor. Record the cause and attempt against the finding. A returning checker can verify the fix but cannot give a second blind first impression.

- Skip only a finding about something that is demonstrably not in the piece, and still show it to the user as open, with the reason in half a sentence.
- A correction that needs new reference pictures, paid services or a larger scope goes to the user at once.
- If fixing is impossible, report the fault and the blocked check. Keep an incomplete playable build on hold. Share diagnostic evidence only as permitted.

### Two failed corrections

This holds for severe faults and for findings below the level. If the first correction fails, change something for the second try: the description or assignment, the model or the owner. If the second fails too, stop and ask the user. Say what the fault is, what was tried and which choices there are. What stays is shown as open.

## The look at the whole stage

For each finished scene or stage defined by the quality page, one independent checker reviews the sequence in player order. Preserve the free response before revealing the script and quality page. Compare style, scale, period, mood, sound, story, level and rules across transitions. Identify where the impression changes and why. Apply the same severity and quality criteria. The Director [judges the same scene directly](acceptance.md#judge-the-scene). A mismatch between readings calls for inspection at that moment.

## Report and handover note

The checker reports on **every piece**, also "no finding". A piece without a line was not checked.

The handover to the user says for each piece who checked what and how it was viewed:

- pictures: at full size and one by one, or only small or in an overview
- sound: listened by whom, or not listened
- game, menus and rules: played, or only read

Anything else is called **unchecked**. If no second agent or person is available, write "not checked by anyone else" and do not call the piece finished.

Each **open defect** and each thing **nobody could judge** stands at its piece in one short sentence. Reconcile even minor issues with the [existing findings](../QUEUE.md#before-leaving-or-accepting). Leave repaired faults and matters of taste in the original evidence. Avoid a duplicate log. For example:

| Piece | Checked by | How | Open |
|---|---|---|---|
| Shop menu | second agent | full size; played with keyboard | nobody tried the controller |
| Intro picture 2 | second agent | full size, one by one | the sign is still hard to read after two tries |
| Door sound | second agent | cue sheet and loudness; not listened | nobody has heard how it sounds |
| Price label | Game Director (small correction) | full size | nothing |
| Intro scene | not checked by anyone else | only read by its author | not finished |

## Assignment for the checker

Separate the two phases. Use the same checker when available. For a story follow the [station sequence](story-check.md#2-read-it-blind). Retain the first response before releasing the second message. For a brief, the text being checked is the piece. If the checker also [tests a core rule](concept.md#attack-the-rules), send only the rule text for the free response. Then collect the paper round before sharing the full brief, intent and quality criteria for the informed check.

> You are [ID], an independent observer. Follow [mandatory rules, access and time limits]. Change nothing and do not delegate. Here is [piece and neutral way to view or play it]. For each piece describe freely what you perceive, what happens and what you would do next. For a proposed piece describe what would result. Say how you inspected it and what you already knew. Return this observation now. Wait before consulting any background.

For sound, if the free response omits the apparent source, ask “What do you think made that sound?” before disclosure or leave it unknown.

> Now use [resolved role guide, Testing and Analysis and relevant craft sections], [source, version, decisions and neighbors] and [quality entries]. Follow [resolved path to this guide, Order and Test the premise]. Name what you noticed, missed and would do next. What bad result could still pass the stated test? Compare each point with the source, test whether the source itself works, then answer each applicable quality entry with met, not met or cannot be judged and the location. For a brief include [description questions]. For playable results inspect [each assigned use](acceptance.md#inspect-each-use), report omissions and identify unlisted discoveries. Return one line per piece including method, evidence, severe faults, missed entries, taste and gaps, or “no finding”. Change nothing and do not delegate.
