# A look by someone else

Whoever made a piece knows what it is meant to show and reads that into it. A fresh pair of eyes finds contradictions, missing setups and unusable things. It costs time, so use it where a mistake would be expensive. Whether something is fun, beautiful or well paced is decided by [the user playing](player-feedback.md).

## Who and when

| Moment | Why it pays |
|---|---|
| Before producing much from a plan or script: the story, the plan of the whole game, voice recordings, a long series | a mistake would be copied many times |
| After the first piece of a large or costly series | the sample sets the level for all |
| Once per section the user has [accepted](player-feedback.md#rough-or-final), before it counts as final, and once before a release | story logic, order and use across the whole stretch |
| Code that can lose saves, open security holes or let players' games drift apart | ordinary tests miss these |

Everything else needs no separate checker: rough builds, single small pieces, corrections. The Director looks at them in the game. **Where another page asks for an independent check, this table decides whether it is due.** Bundle what is due into one look at a larger stretch. **Never one check per asset.** The checker did not make the piece. If nobody is available, say “not checked by anyone else” and go on.

For a level, planned or built, the checker recalculates times and distances with [level design](design.md#level-design) and, with enemies, [encounter design](design.md#encounter-design).

Special procedures: a [story](story-check.md#2-read-it-blind) station by station, a level with [scenes along a route](design.md#scenes-along-a-route), a room of a point-and-click adventure with [the stage picture](design-library/stage-picture.md) and [replies to wrong tries](design-library/wrong-tries.md), a [3D object](reference-art.md#handover), a [place that should seem real](world.md#would-it-work-if-it-were-real).

## The level: what counts as good enough

A short [quality page](quality-page.md) says what is intended in this game and what is a defect. Draft it from the user's wishes and reference works before final assets, and let the user confirm it once. It guides makers and checkers. It is no reason to hold up a rough build.

## How closely: three efforts

- **Main characters and the sample that sets the style:** closely.
- **Series:** one sample, then the whole batch together.
- **Everything else:** in passing, in the scene where it stands.

## Order

1. Give the checker only what a player gets: the piece in its surroundings, without plan or explanation. Ask what they see, what happens and what they would do next. No list of questions yet.
2. Then give the script or plan and compare. What is missing or different? Does the plan itself work? Who uses this thing, how do they get there, would it be here at this time?
3. Last use the entries of the quality page that apply: met, not met or cannot be judged, with the place.

The first answer is only free if the checker has not read the plan, also not through an inherited conversation. For sound someone has to listen. Measured values settle timing and level only.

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
- a place, object or person cannot serve its purpose, unless the game explains that or means it
- a person knows what they cannot know
- a needed thing is never introduced
- words and picture disagree
- a step or control cannot be used
- a rule can be won or broken trivially

Fix these before the piece counts as final. Everything else is a note. Cosmetic flaws wait for the [final pass](../WORKFLOW.md#production-priorities). Taste never sends a piece back.

## Below the level

A finding is **below the level** when it names a visible place and the entry of the quality page it misses. In final work it goes back. In rough work it is a note.

## Send it back

Collect the findings, fix them together, then look again at the failing spot and its neighbor. The Director may disagree with a finding that is not severe and says why.

### Two failed corrections

If the first correction fails, change something for the second: the description, the approach, the model or the person. If that fails too, show the user the problem with the choices there are, or leave it out. Do not try a third time the same way.

## The look at the whole stage

For an accepted section or a release one checker goes through the whole stretch in player order. Does style, scale, period, mood, sound and story hold together across the transitions? The Director [plays the same stretch](acceptance.md#judge-the-scene).

## Report and handover note

Say in a few lines who looked, how (played, watched, read, listened) and what is open. What nobody looked at is called unchecked.

## Assignment for the checker

Separate the two phases. Use the same checker when available. For a story follow the [station sequence](story-check.md#2-read-it-blind). Retain the first response before releasing the second message. For a brief, the text being checked is the piece. If the checker also [tests a core rule](concept.md#attack-the-rules), send only the rule text for the free response. Then collect the paper round before sharing the full brief, intent and quality criteria for the informed check.

> You are [ID], an independent observer. Follow [mandatory rules, access and time limits]. Change nothing and do not delegate. Here is [piece and neutral way to view or play it]. For each piece describe freely what you perceive, what happens and what you would do next. For a proposed piece describe what would result. Say how you inspected it and what you already knew. Return this observation now. Wait before consulting any background.

For sound, if the free response omits the apparent source, ask “What do you think made that sound?” before disclosure or leave it unknown.

> Now use [resolved role guide, Testing and Analysis and relevant craft sections], [source, version, decisions and neighbors] and [quality entries]. Follow [resolved path to this guide, Order and Test the premise]. Name what you noticed, missed and would do next. What bad result could still pass the stated test? Compare each point with the source, test whether the source itself works, then answer each applicable quality entry with met, not met or cannot be judged and the location. For a brief include [description questions]. For playable results inspect [each assigned use](acceptance.md#inspect-each-use), report omissions and identify unlisted discoveries. Return one line per piece including method, evidence, severe faults, missed entries, taste and gaps, or “no finding”. Change nothing and do not delegate.
