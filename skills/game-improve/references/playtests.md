# Playtests by symptom

| Symptom | Comparison or follow-up test | What to preserve |
|---|---|---|
| Unclear start | Play with a fresh test profile until the first meaningful action. Compare the visible prompt with the actual input. Knowing the solution limits what you can infer about beginners. | Experienced players can skip hints. |
| Incorrect control response | Check press, hold, release, loss of focus and pause separately. After remapping a control, compare the prompt with the actual action, including after a restart. | Other devices, stored bindings and menu navigation still work. |
| Difficulty feels unfair | Retry the same encounter with the same seed. Examine warning, impact time, dodge window and feedback separately. Test readability before reducing enemy stats. | Preserve the intended challenge and other difficulty modes. |
| Object blends into the scene | Inspect at gameplay distance and in motion. Check the silhouette against a neutral background, then vary light, material or background one at a time. For GLB, also check scale, pivot and collision after reimport. | Style, animation and interaction distance stay consistent. |
| HUD is hard to read | Compare the smallest target resolution, longest translation and both bright and dark backgrounds. Check that players can identify critical states without relying on color. | Actions stay unobscured and focus stays visible. |
| Dialogue or effects interfere | Compare the same scene with and without competing audio buses at a fixed listening level. Check rapid repetition, loop transitions and pausing. Event counts cannot establish speech intelligibility. | Warning signals, volume controls and subtitles remain usable. |
| Stutter | Measure the same route several times after warm-up for each variant, matching build type, resolution and frame cap. Compare frame times in milliseconds, including p95, outliers and variation across runs. Measure cold start separately. Use a profiler to distinguish CPU, GPU and asset streaming costs. | Match image quality and game speed. Leave differences within normal variation unresolved. |
| Lost progress | With a copied test save, try loading, dying and restarting before and after a checkpoint. Compare inventory, world state and one-time events. | Existing saves remain readable. |

## Example decision

A door clicks several times while the player holds the interaction button. Log input, interaction calls and audio starts for one press held for a second. If one call produces multiple audio starts, investigate playback. If there are multiple calls, check input handling first. If the design calls for one click per press, the next press must still make a sound. A blanket cooldown could swallow genuine rapid inputs.

## Limits of testing

A headless test can demonstrate state changes. Rendering and the audible mix require appropriate output. For web games, try a browser run with a fixed input sequence, screenshots and state data. For native games, use available engine tests and a graphical build for the target device. Limit conclusions to the platforms actually tested.
