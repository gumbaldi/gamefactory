# Bring the world to life and find visual defects

## Make a place believable

Choose a frequently visited location. From the player's perspective, describe its purpose, who uses it, what just happened and what reacts to the player. Check which answers the scene already conveys. Preserve intentional emptiness, contrast and areas of visual rest.

| Approach | Targeted improvement | Follow-up test |
|---|---|---|
| Identity and orientation | Give a generic intersection a landmark recognizable from several directions. | Is the way back easier to find from player height without a map? |
| Signs and lettering | Give a door sign, a shop front and an event poster each its own form, material and mounting. Design it as a graphic and keep only the palette and line of the game in common. | Who put it up, for whom, with what money and from what distance is it read? |
| Signs of use | Add worn edges to handles, foot traffic marks on busy paths or tools beside a repair. | Do scale, gravity, reach, materials and history make sense together? |
| Movement and sound | Add fabric in the wind, distant activity, spatial sounds or changing light from a plausible source. | Are the wind direction and sound sources consistent? Are synchronized loops noticeable? Are warnings still audible? |
| Inhabitants | Give characters a task, a reaction to proximity or a way to resume after an interruption. | Check behavior from a distance, on returning and when a path is blocked. |
| Consequences | Leave visible evidence of an event, such as a repaired bridge or a deserted market. | Do world state, collision, dialogue and saved progress agree? |
| Detail distribution | Start with major shapes and focal points, then mid-sized groups of objects, then fine details where players look. | Can players still distinguish important objects from decoration? Are passages clear? |

**Workshop example.** An open engine, a matching wrench and a broken trail of oil leading to a drain pan suggest work in progress. Test whether players mistake the trail for a route marker. If only the wrench is interactive, keep its familiar cues visible.

When asked to implement, develop one representative area first. Compare before and after and expand the approach only where it shows a benefit. Prefer existing assets. Document the source and usage rights of new assets.

## Visual walkthrough

1. **Capture a reference.** Match camera, resolution, field of view, renderer, quality, time of day and, where possible, animation phase. Include an overview, normal gameplay distance and a close-up. Inspect the actual images. Headless runs and pixel differences alone cannot establish visual quality.
2. **Check motion.** Pan slowly, turn quickly, approach objects, back away, follow walls and cross area boundaries. Record issues with a short image sequence or video and a reproducible camera position.
3. **Choose edge cases.** Compare bright and dark areas, backlighting, other aspect ratios and available quality levels. For 2D, include camera scrolling and zoom. For 3D, include visibility limits and levels of detail.

| Symptom | Isolate the cause and apply a targeted fix |
|---|---|
| Floating, sunken or overlapping objects | Compare side view, pivot, scale and collision shapes. Correct placement or the source asset. |
| Flickering surfaces, holes, invisible backs | Isolate overlapping faces, face normals and depth precision. Remove duplicate geometry or correct orientation. |
| Distorted textures, seams or obvious repetition | Compare a UV checker, texel density, tile edges, filtering and mipmaps. For sprites, check atlas padding and subpixel motion. |
| Incorrect gloss, dark spots or light leaks | Test a neutral material and individual lights. Check color profile, normals, shadows, geometry gaps and baked lighting one at a time. |
| Objects pop in or disappear | Test the transition distance from both directions. Check levels of detail, visibility limits and bounding volumes. |
| Sliding feet, clipping or camera jumps | Step through frames to compare ground contact, movement speed, animation transitions and camera collision. |
| Unstable edges, ghosting or incorrect transparency | Compare motion with a still frame. Vary antialiasing, particles, draw order and alpha import separately. |

After a fix, repeat the same walkthrough and check a second angle. When adding detail, compare frame times, memory and loading behavior. Reject improvements to still images that obscure enemies or introduce stutter. Report technical defects, artistic suggestions and unverified hypotheses separately.
