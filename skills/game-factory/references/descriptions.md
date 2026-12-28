# Describe a piece before it is made

A **description**, also called a brief or prompt, is the text a piece is made from: a picture prompt, a request for a sound, the plan of a comic page, an order to another agent or person. What it leaves open, the maker or generator fills by guessing. What it gets wrong ends up in the piece.

Write what is needed, not as much as possible. A longer text easily contradicts itself.

## Every description

Read the relevant scene or script first, if there is one. Reuse the [design decision](design-checks.md#look-for-blind-spots) or resolve it now within your authority. Give the maker or generator the intended effect and the facts missing from its references, including what has happened and what must stay hidden.

For people, places and objects, ask who belongs here now and why. Walk through how someone reaches, uses and leaves the place or object. Describe the details that make its purpose clear and its use possible in this world.

| Point | What to write |
|---|---|
| Purpose and place | why the game needs it, where and when the player meets it |
| Show or do | what must be seen or heard, or what the piece must do |
| Main point | the one thing to notice first |
| Style | a reference picture, sound or page; attach it where the generator takes one |
| Neighbours | what it stands next to and has to fit |
| Keep out | what must not appear |
| Format and limits | size, length, file type, [budget](budgets.md) |

Take the look from the [style guide](style-guide.md) and the level from the [quality page](quality-page.md). Copy only what applies to this piece.

- **Count** people, hands and things, and give each a place with enough room. Check a number before you copy it from the script.
- **Correct by replacing.** Delete the old wording. Never leave it next to the new one.
- **Series:** write one shared part and a short difference for each piece.

Read it once as a stranger: what would come out of this text? Before costly production or a long series [someone else checks it](independent-check.md#check-a-description-before-it-is-produced). To let another agent or program make a picture, see [Get the pictures](reference-art.md#get-the-pictures).

## Add for its kind

### Rule or scripted behavior

Give the starting state, player input or trigger, visible response and what persists. Trace the effect into the next decision. Include one case where the effect must not fire, such as a repeated input after loading. See the [locked door](feature-rules.md#example-f01-a-locked-door) and [behavior tests](testing.md).

### Picture or comic

- the exact moment, not a course of events
- camera and layout
- for each figure: looks, place, pose, gaze, feeling and what the hands do
- light and colour that fit this place and time
- room for text

More: [storyboards](design.md#storyboards-and-cinematics), [the stage picture of a room](design-library/stage-picture.md). Reference pictures for a 3D object follow [3D object](#3d-object) instead.

### Texture

- material
- scale: how many metres one tile covers
- pattern size, direction and wear
- whether it must repeat without a seam
- no painted light or shadow, unless the style paints them

### Graphic element

- meaning
- states, such as normal, selected and locked
- smallest size on screen
- what it sits on, and where it is transparent

More: [UI graphics](ui-design.md#create-and-check-ui-graphics).

### 3D object

The chosen pictures and the fact sheet are the description: follow [Reference pictures and handover](reference-art.md). Picture prompts there ask for a [plain background and even light](reference-art.md#write-the-prompts), not for a scene.

### Sound

- the event that starts it
- for a physical source, its size, weight and material
- how it moves and how hard it strikes or stops, where relevant
- listener distance and surroundings, including which echoes or reverberation belong in the clip and which the game adds
- length, start and end
- number of variants
- what it must be heard over

More: [effects](audio-production.md#music-and-effects).

### Music

- situation in the game
- tempo and instruments
- course: how it starts and what changes when
- loop or end
- room for speech and warnings

More: [music](audio-production.md#music-and-effects).

### Voice

Use the skill game-voice-production if it is available; its voice design page says how to direct a performance. Otherwise follow [voice direction](audio-production.md#voice-direction-and-qwen3-tts).

## Example

A picture prompt for an invented game:

> Intro picture 2. It follows picture 1: same evening, same red coat. The player learns that the lighthouse is dark. Moment: Mara has just opened the door at the foot of the tower and looks up. Camera: outside, behind her shoulder, tilted up along the stair. Mara is alone. Her right hand is on the door handle, her left holds an unlit lantern. She stands still, worried. Grey evening light from outside, dark inside, no lamp lit. Main point: the dark at the top of the stair. Style: the attached picture 1. No other people, no text. Keep the lower fifth calm for a subtitle. 1920 x 1080.
