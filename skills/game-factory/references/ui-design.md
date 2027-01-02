# HUD, menus and UI graphics

A proposal for designing and checking the user interface (UI), including the HUD (heads-up display: information on screen during play). Controls, focus and accessibility in detail: [interaction](interaction.md).

## Design HUD and menus

For a new direction or major redesign, [show a visual preview](visual.md) in the real screen area before full implementation. Respect project approvals and reuse approved designs. Show key states over calm and busy scenes. Say what must catch the eye first, which action follows and what can wait.

| Situation | Draft and counter-check |
|---|---|
| Danger during play | Place the warning next to the display it concerns. Are target, enemy and escape route still visible? |
| Competing notices | Trigger them together at the smallest supported size. Check entrance, peak overlap and exit. Can the player still see and act on the urgent cue? |
| Menu with several states | Show focus, selection, lock and running action separately. Can the focus sit on another option than the current selection? |
| Other input devices | Show the active key or button. Check focus order, back, touch areas and fingers covering content, for the supported input types. |
| Little space | Combine the smallest target screen, large numbers, a long translation and an enlarged font. Check that values and units stay together. |
| Motion and color | Stop the animation and remove the color. Can warning, progress and availability still be told apart by text or shape? |

A shield takes time to turn. If the solid arc jumps straight to the requested direction, a player may trust it and take a hit there. Draw the solid arc where the shield actually blocks and use a separate marker for the target. Try a hit from that side during the turn and again as protection arrives. What would the player predict each time?

For a healing potion with a stock of zero, the symbol stays visible for orientation, the number stays readable, and the focus frame is independent of the lock mark. When a potion is picked up, its availability changes without the layout jumping. Also check the way back after use.

List the graphics you need only after these states are known.

## Create and check UI graphics

For symbols, font characters and sprite atlases (many small pictures in one image).

1. Check components, fonts, atlas data and actual imports. List each needed ID, function, target size and variants. Reuse matching sprites under their existing IDs. Add only missing glyphs to shared sets. Keep variants justified by style, readability or separate loading.
2. Separate symbol, frame, focus and state when they change independently. Draw variable connections from the layout data. Set numbers, names, costs, translations and key hints at run time. Check whether fixed word marks need translation too.
3. For an atlas, plan order, empty cells and spacing. When you generate images, [describe them](descriptions.md#graphic-element), use the approved reference and name each part you need. Then check every symbol and every character, including needed accented letters, punctuation and digits.
4. Measure rectangles on the original image. For repeated work, use the importer or [atlas measurements](tools.md#measure-sprite-cells). Compare IDs with the expected set. Check duplicates, empty or out-of-bounds frames and edge contact against planned blanks, padding, trimming and rotation. Verify transparency on light and dark backgrounds, clipping and neighboring pixels at target size. Correct faulty entries individually.
5. Load the graphic through the real import path. Check each affected state at original size. When you merge graphics, switch all users over and check for remaining references before removing old files.
