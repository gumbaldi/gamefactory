# Review visual design

Open an approved reference and the matching in-game view. Compare at the same target size, camera position and lighting. If no reference exists, use recurring features across several views as a provisional standard. Account for intentional exceptions such as a rival faction or an alarm state.

For a playable comparison, switch between **Before** and **After** without moving the camera or resetting play. Keep the active label and switch key clearly visible. For a blind comparison use **A** and **B**. Walk the same path in both versions on the [target GPU](budgets.md#carry-the-budget-into-the-work). A remark about one view tells you nothing about a version the player never saw.

| Question | Follow-up test |
|---|---|
| What catches the eye first? | Show a short clip in motion. Can players distinguish danger, available actions and decoration in time? Temporarily tone down only the competing element. |
| What makes this game recognizable? | Cover the title and logo. Compare shape language, typography, materials and lighting in several views with the style reference. Identify exactly which feature is missing. |
| Does meaning stay consistent? | Follow an icon from the menu into the HUD. Compare function, shape, colors and disabled, active and selected states. Repeat in grayscale. |
| Is the level of detail right? | Inspect characters and props at gameplay distance. Compare silhouettes, surfaces and outlines with neighboring objects. Look for shimmering in motion. |
| Does the typography work? | Test the longest strings, changing numbers, special characters and remapped keys at the smallest supported display size. |
| Where does implementation diverge? | Place the design and capture side by side. Compare spacing, cropping, contrast, layers and obscured actions. Distinguish necessary aspect ratio adaptations from defects. |
| Are variants redundant? | Trace similar assets to the components using them. Check when they load, how they scale and which states they represent before merging them. |

Check whether a limit can be met by making the important part harder to recognize. For held objects, compare subject, hands and sleeves separately in matched views. Inspect silhouette, apparent size, lower-edge crop and perspective through use at play speed. Test recognition without the name, then restore the normal interface. Keep visible hands where they support the design or communicate an action. If the standard remains uncertain, [compare framing](design-checks.md#when-another-game-helps) without importing a universal size or pose.

For world text, props and equipment [inspect each use](acceptance.md#inspect-each-use). Include the entire action at speed and compare its cues with what actually happens.

A generic-looking interface alone does not establish a usability defect. Describe the specific confusion. For instance, a new border might resemble the established selection marker and make two options appear active. After correction, check that the real focus indicator still stands out.
