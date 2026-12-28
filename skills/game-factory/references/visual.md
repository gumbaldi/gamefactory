# Design game visuals

For integrated work use the target game. For a standalone asset or preview use the available references and leave integration open. Change the game only when asked to implement. If a design already exists, start at the relevant step. Review an existing look with [visual review](visual-review.md).

1. **Study the references.** Open the chosen reference, relevant approved views and production notes. Determine which features, quality criteria and production steps carry over. Check the actual scene, target devices, input methods, existing components and source files. Flag missing evidence and distinguish required constraints from your assumptions.
2. **Define the look.** Identify the most important player decision, the intended mood and recognizable features such as silhouette, materials, type and the role of color. If the style is open, show distinct treatments of the same scene. A style also sets the performance cost: choose it for the target device, using [Performance budgets](budgets.md). For a style guide, document counterexamples and permitted exceptions as well, using the [style guide method and template](style-guide.md).
3. **Show a preview.** For a new direction, major redesign or series make one sample first. Preview an image, prototype or rendered sample in the context of play. Explain placement, interaction and key state changes. If the project or brief leaves the direction undecided, show it once in play, together with the rest of the look, before producing the full set. Respect explicit instructions about approvals or autonomy. Proceed directly with approved designs and small corrections within the established style.
4. **Produce the assets.** Use the game's [quality page](independent-check.md#the-level-what-counts-as-good-enough) for final assets and a [description](descriptions.md) for what others or a generator will make. Reuse existing components. For UI, follow [HUD, menus and UI graphics](ui-design.md). For 3D, check multiple views, rigs and clips as applicable. Compare a sample against the reference under matching camera and lighting conditions. Preserve editable sources. Choose tools and export formats to suit the project. For the few 3D objects that carry the game follow [Reference pictures and handover](reference-art.md): it leads from designs and a choice through model sheet and fact sheet to modeler and reviewer.

   **Pictures you need to generate or obtain** come from the sources in [Get the pictures](reference-art.md#get-the-pictures). If none works, say what is missing and offer what can be done without: pictures from the user, shapes and vector graphics drawn in code or an editor, or existing assets whose license permits the use. Go on with a substitute only with the user's explicit go. Call it a placeholder unless the user accepts it as final, and report which planned pictures are missing. Work that needs no new picture goes on as usual. For important 3D objects, the rule there for modeling without pictures applies.

5. **Compare at player scale.** Place the design and actual export side by side at the same size. For integrated work use the normal game view. Check readability, focus, motion and a challenging background. Test affected states and target devices. Report deviations, outstanding tests and approval status. A concept image alone cannot establish that the design works in the game.
6. **Judge it in the scene.** Fix [severe faults](independent-check.md#severe-faults). [Someone else looks](independent-check.md#who-and-when) at the sample of a series and at an accepted section. Whether it is beautiful is decided by the user, best with [options side by side](decisions.md).

## Further resources

For detailed Blender work see [the Blender workshop](blender.md), for specialist tool workflows [tools](tools.md).

- Style and series production: [Style guide](style-guide.md)
- Interaction and layout: [HUD, menus and UI graphics](ui-design.md), [controls and accessibility](interaction.md)
- Models and materials: [Art](art.md#from-draft-to-game-object), [Characters and surfaces](characters.md)
- Which tool: [Free tools](free-tools.md)

Keep project-specific style decisions, images and test evidence in the game's repository.
