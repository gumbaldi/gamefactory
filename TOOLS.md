# Tool catalog

[Overview](README.md) · [Practice guide](FIELD_NOTES.md)

The first choice depends on the result the game needs.
The tables are not a shared installation list.

## 3D and rendering

| Task | First choice | Status and check |
|---|---|---|
| Playable scene, lighting, shaders and import | Godot 4 | Tested for 3D scenes under Linux and in the browser. Test the specific import separately. |
| Simple geometric placeholders or many variants | GDScript with Godot primitives or SurfaceTool | Tested. Check dimensions and silhouette at play distance. For elaborate shapes, switch to Blender. |
| Detailed models, UVs, skeleton and animation | Blender | Proposal. Export one model as GLB and check size, pivot, materials and, if applicable, animation in the engine. |
| Recurring parts, variants and previews | Blender with Python (bpy) | GLB export tested. Generate two variants without operating the interface, export again and compare the results. |

## Images and surfaces

| Task | First choice | Status and check |
|---|---|---|
| Painting, reworking concept art, texture details | Krita | PNG export tested. Keep layers and assess the PNG export at game size. |
| Logos, icons, signs and HUD | Inkscape | Proposal. Keep the SVG as source and check legibility at the smallest display size. |
| Masks, cutouts and corrections to raster images | GIMP | Proposal. Check transparent edges on light and dark backgrounds. Add it only if the existing editor is not sufficient. |
| Repeatable, tileable PBR materials | Material Maker | Godot export unstable. Check color, normal and roughness maps on a large surface under moving light. |
| Scale many images, convert them and assemble comparison sheets | ImageMagick | Comparison sheet tested. Write to a separate output folder and spot-check dimensions, alpha and color fidelity. |

## Generative tools

| Task | Tool | Status and check |
|---|---|---|
| Style directions, color variants and model templates | Image generation in ChatGPT | Proposal. Specify the same image composition, compare variants and correct contradictions between views. |
| Local image variants with repeatable work steps | ComfyUI | Candidate. Check hardware and model rights, then save and rerun the workflow, model version and seed. |
| Rough 3D shape from a single image | TripoSR | Candidate. Check the back side and the time until a cleaned model. |
| Alternative 3D drafts from image references | Hunyuan3D and TRELLIS | Candidates. Use the same reference and compare geometry, surfaces, memory requirements and rework per model version. |

Before choosing a local model, check the operating system, GPU, graphics memory and
terms of use for the software, model weights and outputs separately. For the
comparison, what counts is the time until a usable game object, including
corrections, UVs, material and export. For simple shapes, include direct modeling
as a comparison.

## Tests and delivery

| Task | Tool | Status and check |
|---|---|---|
| Check game logic reproducibly | Godot in headless mode | Tested for automated tests. For image quality, also start the game graphically. |
| Serve a web export locally | Python 3 with http.server | Tested for simple static tests on loopback. For special headers or HTTPS, reproduce the target setup. |
| Control a browser, record images and measurement data | Node.js with Playwright and Chromium | Tested for fixed camera points and input sequences. Log the browser and the actual renderer. |
| Check local delivery with HTTPS and defined headers | nginx | Tested for web tests. Check responses and startup in a fresh browser profile. |

## Text and language

Writing guides for authors, including the required edit pass before the user sees player text, are listed in [Write the words](skills/game-factory/references/story.md#write-the-words).

## Speech samples

| Task | First choice | Status and check |
|---|---|---|
| Design your own German character voice | Qwen3-TTS VoiceDesign and Base | Tested locally on CPU for short [listening samples](FIELD_NOTES.md#german-speech-samples). Judge expression and voice consistency by ear. |
