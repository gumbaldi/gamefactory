# Design game visuals

For integrated work use the target game. For a standalone asset or preview use the available references and leave integration open. Change the game only when asked to implement. If a design already exists, start at the relevant step. Review an existing look with [visual review](visual-review.md).

1. **Study the references.** Open the chosen reference, relevant approved views and production notes. Determine which features, quality criteria and production steps carry over. Check the actual scene, target devices, input methods, existing components and source files. Flag missing evidence and distinguish required constraints from your assumptions.
2. **Define the look.** Identify the most important player decision, the intended mood and recognizable features such as silhouette, materials, type and the role of color. If the style is open, show distinct treatments of the same scene. A style also sets the performance cost: choose it for the target device, using [Performance budgets](budgets.md). For a style guide, document counterexamples and permitted exceptions as well, using the [style guide method and template](style-guide.md).
3. **Show a preview.** For a new direction, major redesign or series, apply the brief and result checks in steps 4–6 to the sample before showing it. Preview an image, prototype or rendered sample in the context of play. Explain placement, interaction and key state changes. If the project or brief leaves the direction undecided, seek feedback before producing the full set. Respect explicit instructions about approvals or autonomy. Proceed directly with approved designs and small corrections within the established style.
4. **Produce the assets.** New assets need the game's [quality page](independent-check.md#the-level-what-counts-as-good-enough) first. A picture prompt or other [description](descriptions.md) you produce from is [checked by someone else](independent-check.md#check-a-description-before-it-is-produced) before production. Reuse existing components. For UI, follow [HUD, menus and UI graphics](ui-design.md). For 3D, check multiple views, rigs and clips as applicable. Compare a sample against the reference under matching camera and lighting conditions. Preserve editable sources. Choose tools and export formats to suit the project. Before you model an important 3D object, follow [Reference pictures and handover](reference-art.md): it leads from designs and the user's choice through model sheet and fact sheet to modeler and reviewer.

   **Pictures you need to generate or obtain** come from the sources in [Get the pictures](reference-art.md#get-the-pictures). If none works, say what is missing and offer what can be done without: pictures from the user, shapes and vector graphics drawn in code or an editor, or existing assets whose license permits the use. Go on with a substitute only with the user's explicit go. Call it a placeholder unless the user accepts it as final, and report which planned pictures are missing. Work that needs no new picture goes on as usual. For important 3D objects, the rule there for modeling without pictures applies.

5. **Compare at player scale.** Place the design and actual export side by side at the same size. For integrated work use the normal game view. Check readability, focus, motion and a challenging background. Test affected states and target devices. Report deviations, outstanding tests and approval status. A concept image alone cannot establish that the design works in the game.
6. **Get it checked.** Every new asset, even a single picture or menu that the Game Director made alone, needs [a check by someone who did not make it](independent-check.md) (the brief before it, see step 4). A small correction is checked by the Game Director, who notes that. Severe faults and pieces [below the level](independent-check.md#below-the-level) are fixed before the user sees the result, and the handover says what is open or unchecked.

## Further resources

For detailed Blender work see [the Blender workshop](blender.md), for specialist tool workflows [tools](tools.md).

- Style and series production: [Style guide](style-guide.md)
- Interaction and layout: [HUD, menus and UI graphics](ui-design.md), [controls and accessibility](interaction.md)
- Models and materials: [Art](art.md#from-draft-to-game-object), [Characters and surfaces](characters.md)
- Which tool: [Free tools](free-tools.md)

Keep project-specific style decisions, images and test evidence in the game's repository.
