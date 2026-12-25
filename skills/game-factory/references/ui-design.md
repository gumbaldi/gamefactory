# HUD, menus and UI graphics

A proposal for designing and checking the user interface (UI), including the HUD (heads-up display: information on screen during play). Controls, focus and accessibility in detail: [interaction](interaction.md).

## Design HUD and menus

Preview in the real screen area. Show the most important information over a calm and over a busy game scene. Say what must catch the eye first, which action follows and what can wait until the player looks for it.

| Situation | Draft and counter-check |
|---|---|
| Danger during play | Place the warning next to the display it concerns. Are target, enemy and escape route still visible? |
| Menu with several states | Show focus, selection, lock and running action separately. Can the focus sit on another option than the current selection? |
| Other input devices | Show the active key or button. Check focus order, back, touch areas and fingers covering content, for the supported input types. |
| Little space | Combine the smallest target screen, large numbers, a long translation and an enlarged font. Check that values and units stay together. |
| Motion and color | Stop the animation and remove the color. Can warning, progress and availability still be told apart by text or shape? |

Example: a healing potion with a stock of zero. The symbol stays visible for orientation, the number stays readable, and the focus frame is independent of the lock mark. When a potion is picked up, its availability changes without the layout jumping. Also check the way back after use.

List the graphics you need only after these states are known.

## Create and check UI graphics

For symbols, font characters and sprite atlases (many small pictures in one image).

1. Check the components, fonts, atlas data and imports in use. For each needed element list ID, function, target size and existing variants. Keep variants that serve their own purpose, such as better readability at small sizes.
2. Separate symbol, frame, focus and state when they change independently. Draw variable connections from the layout data. Set numbers, names, costs, translations and key hints at run time. Check whether fixed word marks need translation too.
3. For an atlas, plan order, empty cells and spacing. When you generate images, [describe them](descriptions.md#graphic-element), use the approved reference and name each part you need. Then check every symbol and every character, including needed accented letters, punctuation and digits.
4. Check real transparency on light and dark backgrounds. Measure the rectangles on the original image. At the target size, check for clipped outlines and pixels from neighbor cells. Correct faulty entries one by one.
5. Load the graphic through the real import path. Check each affected state at original size. When you merge graphics, switch all users over and check for remaining references before removing old files.
