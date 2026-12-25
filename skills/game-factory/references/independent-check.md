# Check by someone else and handover note

Whoever made a piece knows what it is meant to show and reads that into it. So a picture, scene or rule can look right to its maker and still make no sense to a player, or be clearly weaker than this game needs. This page says who else looks at it, when, against what, and what the user is told.

A **piece** is one thing you can judge by itself, such as a picture, a menu, a scene, a line of dialogue, a level or a rule.

## Who and when

| What was made | Who checks | When |
|---|---|---|
| New content or a series that players see, hear or have to understand, also a single new picture or menu | Someone who did not make it: a second agent or a person. The Game Director does not count for own work. | Before the user sees it as a result |
| A brief or script that something will be produced from: picture prompt, scene plan, level plan, work packages with levels or scenes, script | The same kind of checker, with the [questions for a description](#check-a-description-before-it-is-produced) | Before anything is produced from it |
| A small correction: content and meaning stay as they were, such as a typo, a shifted label or a color value | The Game Director, who notes that | Before handover |

This holds on every path, also for a small task without a team. One checker takes many pieces, so hand them over together, finished, in [bundles](#how-closely-three-efforts). Code is checked by its tests.

Three cases have their own detailed procedure; follow it:

- **Story:** the reader goes [station by station without the plans](story-check.md#2-read-it-blind).
- **Level or scene, planned or built:** the checker also gets [level design](design.md#level-design) with [scenes along a route](design.md#scenes-along-a-route) and, with enemies, [encounter design](design.md#encounter-design), and recalculates times and distances. For a room of a point-and-click adventure it also gets [the stage picture of a room](design-library/stage-picture.md) and [replies to wrong tries](design-library/wrong-tries.md). *Level* means every unit of play, also a region, round, chapter, era or puzzle; routes, times and distances count only where there are places to walk through. In a package plan it also reports each package whose [roles](roles.md) are missing or do not fit the work. A missing entry is filled in before that package starts.
- **3D object:** the [reviewer in the handover](reference-art.md#handover).

## The level: what counts as good enough

Each game has a short **quality page**. It says what counts as good enough for this game, what is intended and what is a defect. [Write the quality page](quality-page.md) has the template.

- **Who:** the Game Director drafts it from the user's wish and reference works. The user confirms it once, and again when the style changes. Ask it together with the other questions about direction, not piece by piece.
- **New game:** draft it before the first content.
- **Existing game without the page:** draft it before the next new content, from the look and the statements that exist. A small correction needs no page and no question. Finished content is not checked again.
- **No answer yet:** work and check with the draft. The handover calls the level **unconfirmed**.
- **Where:** `.gamefactory/quality.md`, or where the game keeps such pages. Link it from `.gamefactory/project.md`, the page that points to the project's sources; create that page if it is missing. Makers and checkers get the sections of their areas, not the whole page.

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

1. Give the checker only the piece, as the player gets it and next to its neighbours: the picture at full size and among the pictures around it, the object in its scene, the line in its conversation. No script, no plan, no quality page, no explanation. Whoever checks a result has not read its description before, so it is not the agent or person who checked the brief.
2. Ask first for a free description: what is there, what happens, what would you do now? Do not add a tick list or area questions; the checker then looks only for what is listed.
3. Then give the script or description and go through it point by point: which point is missing in the piece or differs? Also ask where the piece contradicts itself. A brief is compared this way with the script or background it comes from. For people, objects and places, check how they work in the game's world, even where the piece follows the brief exactly.
   - Can a player tell what each thing is and what it is for?
   - Who uses it? Follow that person step by step. How do they get there, get on or in, pass through, use it and leave? Can they do so safely where they need to?
   - Would it be in this spot, on this side, at this time? Can each person be here, and why are they here?
4. Last give the sections of the quality page for the piece's areas. Each entry is answered with **met**, **not met** or **cannot be judged**, and with the place.

**Sound:** agents cannot hear. Their check covers the cue sheet (which sound plays when), the brief and measured values such as loudness and length. How it sounds stays unchecked until a person has listened; an entry about it is answered with cannot be judged.

## Check a description before it is produced

A wrong [description](descriptions.md) is cheaper to mend than what was made from it. Check it in the [order](#order) above: free first (what would come out of this text?), then against the script, then against the quality page. Add to the second part of the assignment:

> These are descriptions; nothing is produced from them yet. Answer for each: Is it possible: can all of it exist, happen and be seen at that place and moment? Is it free of contradictions, also between an old instruction and its correction? Count the people, hands and things: do the numbers agree, and is there room and a place for each? Does it fit the script and the quality page? Does it ask one picture or panel for several main points of attention? Quote the sentence for each fault.

A fault found by these questions sends the description back before anything is produced, like a severe fault. A wish for other wording or more detail is taste. A correction replaces the old wording; check the corrected text again. A series is checked once: its shared part with all the differences.

## Severe faults

A fault is **severe** when a player would notice it and it breaks sense, use or progress:

- something is impossible or contradicts itself
- a place, object or person cannot serve its purpose or cannot be where it is, unless the game explains this or explicitly makes it intentional
- a person knows what they cannot know
- a needed thing is never introduced
- words and picture disagree
- a step or control cannot be used
- a rule can be won or broken trivially

Taste, polish and small slips are not severe. Name them. A rough finish or a small slip still sends the piece back when it is [below the level](#below-the-level); taste never does.

## Below the level

A piece is **below the level** when it misses an entry of the quality page. The finding needs both:

- a place that can be seen or heard (in a brief or script: the sentence), and
- the entry it misses.

Without both it is taste: note it, and it does not hold the piece back.

How small the miss looks does not matter. Neither does it matter that the piece is called a sample or a placeholder. Whatever the user is asked to judge is held to the level, or the exception stands next to the question, such as "The face is a placeholder; please judge only the size."

For example, the page says "P1: drawn edges are crisp". A wall texture is soft, so it goes back without asking the user. In a game whose page asks for soft, painted surfaces, the same softness passes.

## Send it back

A severe fault and a finding below the level go back and are fixed **before the user sees the piece**, also when the Game Director disagrees. Then check the corrected piece again.

- Skip only a finding about something that is demonstrably not in the piece, and still show it to the user as open, with the reason in half a sentence.
- A correction that needs new reference pictures, paid services or a larger scope goes to the user at once.
- If fixing is impossible, for example because a usage limit is reached, show the piece and name the fault with it.

### Two failed corrections

This holds for severe faults and for findings below the level. If the first correction fails, change something for the second try: the description or assignment, the model or the owner. If the second fails too, stop and ask the user. Say what the fault is, what was tried and which choices there are. What stays is shown as open.

## The look at the whole stage

Single pieces can pass and still not fit together. So each finished scene or stage, meaning one unit of play as the quality page names it, gets one more look by one checker, in the same order: free first, then the script, then the page. It looks at style, scale, period, mood, sound, story, level and rules, and names the pieces that do not fit. A misfit goes back under the same rules: it is severe, or it has a place and a missed entry, usually one under "Fits together".

## Report and handover note

The checker reports on **every piece**, also "no finding". A piece without a line was not checked.

The handover to the user says for each piece who checked what and how it was viewed:

- pictures: at full size and one by one, or only small or in an overview
- sound: listened by whom, or not listened
- game, menus and rules: played, or only read

Anything else is called **unchecked**. If no second agent or person is available, write "not checked by anyone else" and do not call the piece finished.

Each **open defect** and each thing **nobody could judge** stands at its piece in one short sentence. Repaired faults and matters of taste do not go into the handover; write them into `.gamefactory/checks.md`. For example:

| Piece | Checked by | How | Open |
|---|---|---|---|
| Shop menu | second agent | full size; played with keyboard | nobody tried the controller |
| Intro picture 2 | second agent | full size, one by one | the sign is still hard to read after two tries |
| Door sound | second agent | cue sheet and loudness; not listened | nobody has heard how it sounds |
| Price label | Game Director (small correction) | full size | nothing |
| Intro scene | not checked by anyone else | only read by its author | not finished |

## Assignment for the checker

Send the first part with the pieces. Send the second part after the first answer, to the same checker.

> You did not make these pieces and you check them. Here they are, each where the player meets it: [paths or how to start the game]. Do not open plans, scripts or other project files yet. For each piece describe freely what you see, what happens and what you would do as a player. Say how you viewed it: full size and one by one, listened or not, played or only read.

> Here is what the pieces are meant to be: [script or description]. First go through it point by point: which point is missing in a piece or differs, and where does a piece contradict itself? Then take these entries of the quality page: [sections for these pieces]. Answer each entry that applies to a piece with met, not met or cannot be judged, with the place. Report for each piece "no finding" or each finding with its place. Mark a finding "severe" if a player would notice it and it breaks sense, use or progress: something impossible or contradicting itself, a person knowing what they cannot know, a needed thing never introduced, words and picture that disagree, a step or control that cannot be used, a rule that can be won or broken trivially. Mark it "below the level" if it misses an entry, and name the entry. Do so however small the miss seems, also when the piece is a sample or a placeholder. Everything else is taste: name it as taste. Change nothing.
