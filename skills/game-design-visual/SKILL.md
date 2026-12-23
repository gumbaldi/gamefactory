---
name: game-design-visual
description: Design and implement visuals for games. Use for art direction, style guides, visual concepts, new HUDs and menus, UI assets, and style decisions for characters, props or game worlds. Use game-improve for visual troubleshooting and game-critic for reviews.
---

# Design game visuals

Reply in the user's language. Work in the target game. Read local instructions and check the working tree. Keep advice, concepts and previews within the requested scope. Change the game only when asked to implement. If a design already exists, start at the relevant step.

Read the target game’s `.gamefactory/project.md` and `.gamefactory/settings.md` (older games: `README.md` and `agents.md` there) when present. Follow local rules and verify the actual entry point, mode and current build against the project sources. Where the project has a state page and index, start there and read only the pages the task needs.

1. **Study the references.** Open the chosen reference and relevant approved views. Check the actual scene, target devices, input methods, existing components and source files. Flag missing evidence and distinguish required constraints from your assumptions.
2. **Define the look.** Identify the most important player decision, the intended mood and recognizable features such as silhouette, materials, type and the role of color. If the style is open, show distinct treatments of the same scene. A style also sets the performance cost: choose it for the target device, using `../game-factory/references/budgets.md` if available. For a style guide, document counterexamples and permitted exceptions as well.
3. **Show a preview.** For a new direction, major redesign or series, first show an image, prototype or rendered sample in the context of play. Explain placement, interaction and key state changes. If the project or brief leaves the direction undecided, seek feedback before producing the full set. Respect explicit instructions about approvals or autonomy. Proceed directly with approved designs and small corrections within the established style.
4. **Produce the assets.** Reuse existing components. For UI, identify real states first, keep variable text and input prompts dynamic, and separate layers that can be toggled independently. For 3D, check multiple views, rigs and clips as applicable. Compare a sample against the reference under matching camera and lighting conditions. Preserve editable sources. Choose tools and export formats to suit the project. Before you model an important 3D object, follow `../game-factory/references/reference-art.md` if available: it leads from designs and the user's choice through model sheet and fact sheet to modeler and reviewer.
5. **Compare in the game.** Place the design and the actual result side by side at the same size. Check readability, focus, motion and a challenging background. Test affected states and target devices. Report deviations, outstanding tests and approval status. A concept image alone cannot establish that the design works in the game.

## Optional Gamefactory resources

Resolve the skill directory through any symbolic links. If the sibling skill is available, consult `../game-factory/references/blender.md` for detailed Blender work and `../game-factory/references/tools.md` for specialist tool workflows. Choose only the sections relevant to the task.

The handbook lives two levels above the resolved skill directory. Use these resources if present. The workflow above also works independently.

- Style and series production — `shared/knowledge/design.md` and `templates/STYLEGUIDE.md`
- Interaction and layout — `shared/knowledge/ui-design.md`
- Icons, type and atlases — `shared/knowledge/ui-assets.md`
- Models and materials — `shared/knowledge/graphics.md`

Keep project-specific style decisions, images and test evidence in the game's repository.
