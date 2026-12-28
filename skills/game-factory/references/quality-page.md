# Write the quality page

The quality page says what counts as good enough for one game. Makers read it before they make a piece. The checker reads it after its first free look. When it is drafted, who confirms it and what a missed entry causes: [the level](independent-check.md#the-level-what-counts-as-good-enough).

## Who writes it and when

The Game Director drafts it from the user's wishes and reference works before the first final content. The user confirms it once, together with the look and sound of the game. One page is enough. It tells makers what this game wants, so that they can decide alone. Nothing waits for it, and nobody reports on its entries one by one. Change it when a [direction from play](player-feedback.md#from-remarks-to-direction) changes the standard.

## How to fill it

- Draft it from the user's wish and reference works. For an existing game use its look, its pages and what the user has said.
- Make one section per area the game has: pictures and textures, 3D objects and movement, HUD (on-screen display) and menus, sound and music, voices, story and dialogue, levels, game rules and feel. Add "Fits together" for what all pieces share.
- At most eight entries per area. A missed entry is a defect. Number the entries, so that a finding can name one.
- Each entry can be checked at a place. For a disputed or costly criterion name a reference that passes and a plausible failure the test would catch. "Looks good" settles nothing. "Every enemy stands out from the wall behind it at the usual distance" does.
- Say what this game wants, never one look. Blocky is no defect in a block game. Write down what is intended and could be taken for a defect. Such a line only protects a piece: it has no number, and nothing is sent back for not matching it. Where a section is only meant for some pieces, such as game views and not character screens, say which.
- The look itself stays in the [style guide](style-guide.md). Link it; do not repeat it.
- Write the page in English ([language rule](documentation.md#language)). Put the question to the user in their language.

## Template

Use the existing tracked quality page or the game’s [shared project documentation](documentation.md#verify-a-shared-handoff). Delete the areas the game does not have and replace the text in square brackets.

```markdown
# What counts as good enough in [Game]

Status: [draft, unconfirmed | confirmed by the user on <date>]
Unit of play: [level, region, map, round, chapter, era, puzzle ...]
Look: [link to the style guide, if there is one]
Reference works: [work or own picture: what is taken from it]

## [Area]

- [P1] [what is good enough, seen or heard at a place]
- Intended, not a defect: [what could be mistaken for one]

## Fits together

- [F1] [style, scale, period, mood, sound, story, level or rules that all pieces share]
```

## Example

For an invented pixel-art adventure:

```markdown
## Pictures and textures

- P1 Pixel edges are sharp; scaling smears nothing.
- P2 Everything that can be used stands out from the background.
- Intended, not a defect: flat colors without shading; no faces on distant figures.

## Sound and music

- S1 A click, a pickup and a door are heard over the music.

## Fits together

- F1 Every object belongs to the 1920s.
- F2 No figure is taller than the doors it walks through.
```
