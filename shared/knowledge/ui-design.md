# Design HUD and menus

Proposal for a preview in the real screen section. Show the most important information over a calm and a busy game scene. Describe what must catch attention first, which action follows, and what can wait until interaction.

| Situation | Draft and counter-check |
|---|---|
| Danger during play | Place the warning next to the relevant display. Remain the target, enemy and escape route visible? |
| Menu with several states | Show focus, selection, lock and running action separately. Can the focus sit on a different option than the current selection? |
| Other input devices | Show the active binding. Check focus order, back, touch areas and fingers covering content for the supported input types. |
| Little space | Combine the smallest target view, wide numbers, a long translation and an enlarged font. Check that values and units stay together. |
| Motion and color | Pause the animation and remove the color. Do warning, progress and availability remain distinguishable through text or shape? |

Example: a healing potion with a stock of zero. The symbol stays visible for orientation, the number remains legible, and the focus frame stays independent of the lock marker. When a potion is picked up, the availability changes without a layout jump. Also check the way back after use.

Derive the necessary [graphic components](ui-assets.md) only once these states are known.
