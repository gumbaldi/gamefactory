# Reference pictures and handover for 3D objects

Do not build an important object from a text description alone. Text leaves shape and proportion open, and the result is weak. First agree on pictures and facts, then model.

## Choose the path

Honor the project's required sources and build method first. Check how the current object was made. A prototype can test motion without qualifying for production. A new design replacing an existing object follows the new design path.

When the method is open, build simple shapes directly in code when a few measurements define them. Prefer [Blender](blender.md) for detailed objects, especially where the player sees how parts fit or move. For a demanding close-up, use the [worker selection guide](team.md) when assigning the modeling. A measured change to an existing object can stay with its original method.

| Request | Path |
|---|---|
| Change to an existing model, such as "make this crate 10 cm taller" | No artist, no new sheet, no team. If a fact sheet or job file exists, change the value there first. Edit the model's source or build script, [check the parts and size](blender.md#check-that-all-parts-hold-together), then check the look and collision in the game. |
| Small props that repeat, such as crates and bottles | One shared picture sheet and one shared fact sheet for the group. No separate artist. |
| New object that carries the game and is seen close up again and again: main character, main vehicle or weapon | All steps below. |
| Any other single object | One design, blockout, details, export check. Leave out alternatives, sheets and rounds the object does not need. |

## Steps for an important object

Reuse approved inputs. Start at the first missing step.

1. **Designs.** Make two or three different designs, each as a three-quarter view (front and one side visible).
2. **Choice.** Choose the one that best fits the agreed direction and note the reason in a line. The user chooses only what they [wanted to decide personally](player-feedback.md#what-reaches-the-user).
3. **More views.** Check side, front, back and any needed top view. Derive only missing views from the chosen picture.
4. **Fact sheet.** Fill in the [template](#fact-sheet-template) and the job file.
5. **Blockout.** Model the main shapes only. Forms that flow into each other in the picture, such as a fender and its headlight brow, belong to one continuous surface. Do not place them against each other as separate pieces.
6. **Compare and check.** [Compare with the model sheet](blender.md#compare-the-model-with-its-model-sheet) ([compare_views.py](../scripts/compare_views.py)). [Check floating parts and size](blender.md#check-that-all-parts-hold-together) ([check_parts.py](../scripts/check_parts.py)). Fix the blockout first, then [judge the bare surface](blender.md#judge-the-bare-surface).
7. **Details.** Add secondary shapes, materials and small features. Match the reference's surface finish and state of repair. Where the style calls for wear, place it [where the object gets handled or damaged](blender.md#uvs-baking-and-materials). How to judge the result and bring it into textures: [Believable surfaces](surfaces.md).
8. **Compare and check again** with both scripts. Inspect the export from the front, side and a rear three-quarter angle. Look along each mounting surface, from above or from the side, to see whether braces and fittings sit flush where intended. A part can touch the body and still stick out on the wrong side. Check the measured size even when the object fills the frame.
9. **Check the export.** Check the file with [check_budget.py](../scripts/check_budget.py). For a standalone preview inspect renders at target scale and leave game placement and runtime checks open. For integration take pictures from the player's camera at the closest and usual viewing distances and check [the heaviest scene and first appearance](budgets.md#carry-the-budget-into-the-work).
10. **Review**, as described under [Handover](#handover).

**Stop rule.** A round is one correction of the detailed model followed by new pictures and numbers. Blockout tries do not count; repairs for a failed check or a fault seen in the game do. After five rounds, or when a round brings no visible gain, go back to the blockout, simplify the design or keep the better version and move on. The overlap number judges proportions in the blockout. Later it hardly moves, even when the model gets clearly better or worse, so the pictures decide. A severe fault or a finding [below the level](independent-check.md#below-the-level) that survives [two corrections](independent-check.md#two-failed-corrections) gets a simpler replacement that works, noted as open.

## Get the pictures

If the game's `.gamefactory/settings.md` names a source, use that one when it is available here. Otherwise take the first that works:

1. An image tool of the running agent.
2. Another installed agent or program that the user has agreed to use.
3. Pictures from the user.

If the task asks only for pictures, stop after the views. Before an order at an outside service, check its scope, which data you hand over and what it costs. If the status of an order is unclear, look it up by its order ID before you order again, or you may pay twice. Ask for consent before you use another subscription or paid service. When another agent only passes a finished prompt to an image generator, give it no further tasks. Request the cheapest suitable model at low effort under the [available controls](team.md#choose-model-and-effort). Model names change, so pick from the installed version: the cheapest model that can call the image tool.

To let another agent or program make a picture:

1. Write the finished prompt yourself. Order it to generate exactly one image with its image tool from that prompt, unchanged, and not to copy, move or print any file or image data. Pass style and reference pictures as inputs.
2. Fetch the picture yourself from the place where that program stores it; its output usually names the run. A successful exit code does not prove that the picture exists, so open the file. Do not let a small model copy it: it may try to pass the image data through a command line and fail although the picture is finished.
3. Judge the picture yourself. For a wrong view, run it again with that view and the chosen picture as inputs and name one correction.

Store every prompt, style picture and result in the game repository. Record origin and rights of each picture where that repository keeps its licenses.

**No image generator and no pictures from the user:** say what is missing. Ask for pictures or for an explicit go to model without them. Never claim pictures that do not exist. With that go, still write the fact sheet, say in it that there is no picture reference, skip the picture comparison and report that it was skipped.

## Write the prompts

These rules are for reference pictures of a 3D object. For every other piece see [Describe a piece](descriptions.md). Before a series or an important object someone else [checks the prompts](independent-check.md#check-a-description-before-it-is-produced).

Ask for a plain background, even light, the whole object and no text or labels. State the real proportions. Name what must stay out. Keep real people, characters and brands of others out of prompts, unless the project's rules allow them. For example:

> Three-quarter view of a small two-door car, front and left side visible. 3.6 m long, 1.6 m wide, 1.5 m high. Whole car, plain light grey background, even light. No text, labels, logos, driver or scenery.

For the model sheet, use the chosen picture as input and ask for orthographic views (no perspective), the same scale in all views and a common ground line. Ask for the views one by one, or check them against each other before modeling. The comparison script reads one sheet picture, so put separate views side by side into one file.

Even good prompts give sheets that are not to scale. In one trial, a car was drawn about 40 percent too wide in the front view compared with its length in the side view. **Never take a dimension from a picture.**

## When sources contradict each other

| Question | What wins |
|---|---|
| Dimensions | The fact sheet |
| Shape | The chosen three-quarter view, then the side view |
| What no picture shows | The artist decides and writes it into the fact sheet |
| A drawn shape that does not fit a fixed dimension, such as an arch too low for the wheel | The dimension. Move the shape as little as possible and report it |

The modeler reports a conflict. The modeler does not average the two versions.

## Handover

Separate design from modeling. Reuse an approved design without a new art assignment.

- **The modeler receives** the chosen three-quarter view, the model sheet, the fact sheet, the job file, the export target and the paths to write. The modeler must look at the pictures, not only read the text.
- **The modeler returns, each round,** comparison pictures, the numbers from both scripts and the open conflicts.
- **The reviewer** did not build the model. Use one for hero objects and for the first piece of a series. Everything else is looked at together [in the walk through the stretch](player-feedback.md#test-and-improve-per-stretch). A model can pass every script and still show holes, ragged seams and loose-looking parts. The reviewer first looks only at the in-game pictures or standalone export views and says what they see, then at the chosen view, the sheet and the fact sheet, last at the quality page, and names each deviation by its visible place, such as "rear wheel arch, left side: flat instead of round". When a build fails, write these places and the construction method to use into the next assignment before you choose a stronger model.

This is the 3D case of the [check by someone else](independent-check.md), which says when a piece goes back, what the handover says and what applies with only one agent.

## Fact sheet template

The fact sheet is for people and agents. Its machine-readable part is the job file of the two scripts. The fields are described at the top of [render_views.py](../scripts/render_views.py).

```markdown
# Fact sheet: <object>

Job file: <path>
Chosen picture: <path> (chosen by <who>, reason)

- Real dimensions, each with its source (measurement, document, user, decision):
- Parts:
- Moving parts, each with its pivot and range:
- Materials per part:
- Three most recognizable features:
- Budget, from the class limits in the project's budget file, measured or guessed:
  - Class:
  - Triangles and drawn surfaces:
  - Materials:
  - Textures (count and size):
  - Distance version (triangles and from which distance, or none):
  - Visible at once:
- Viewing distance: closest and usual:
- Not shown in the pictures (and what was decided):
- Contradictions between pictures (and which source wins):
```

The asset brief and the order blockout, comparison, details are inspired by [blender-game-skills](https://github.com/majidmanzarpour/blender-game-skills) (MIT license).
