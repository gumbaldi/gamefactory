# Style guide: develop a visual identity

A proposal for the start of a project and for larger changes of style. Fill in the [template](#template) in the game repository. Mark drafts, approved references and captures from the game separately.

## From the play feeling to a visible rule

Start with a decision the player takes under real conditions. Example: the player must recognize an exit at high speed. Show the same road section once with a distinct gate shape and once with a lit lane. Keep camera, traffic and speed the same. Check when the turn becomes recognizable and whether the mark still works in rain.

Turn the chosen variant into a reusable rule, such as "Open exits have a continuous lane of light on the floor. Advertising ends above the road." Record a counterexample, such as an advertising strip that points into a dead end. Add an exception only for a purpose a player can recognize.

## Prepare a series

- Choose one typical and one difficult motif. First compare one sample with the reference under the same light, viewing angle and scale.
- Check the outline from a distance, material and contours up close, and readability in motion. Say which features all variants share and which may differ.
- Show a preview while the direction is still open, before producing the series. Move confirmed decisions into the style guide. Compare the first variant built into the game with the draft again.

Related: [design previews and comparison](visual.md), [review visual design](visual-review.md), [HUD, menus and UI graphics](ui-design.md), [how to make objects](art.md#from-draft-to-game-object).

## Template

Copy into the game repository, in English ([language rule](documentation.md#language)). Delete rows that do not apply and the text in square brackets.

```markdown
# Visual style of [Game]

Status and approval [draft or confirmed, date, scope]

## Core idea

- Intended play feel and central player decision [scene]
- Recognizable features [shape, era, material, light]
- Reference images [path, binding features, permitted deviations]
- Counterexamples [what to avoid and why]

## Style rules

| Area | Concrete rule | Reference or counter-check |
|---|---|---|
| Colors and meaning | | |
| Typography, sizes and languages | | |
| Symbols, outlines and spacing | | |
| HUD, focus, selection and lock | | |
| Characters, architecture and props | | |
| Camera, scale and level of detail | | |
| Motion, transitions and effects | | |

## Comparison in the game

- Target devices, resolutions and input methods [selection]
- Reference scene [game state, camera, light, action]
- Difficult case [e.g. backlight or many enemies]
- Comparison [draft, capture, observable success criterion]
- Open decisions and confirmed exceptions [reason and scope]
```
