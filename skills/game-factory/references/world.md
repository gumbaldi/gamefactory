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
2. **Check motion.** Pan slowly, turn quickly, approach objects, back away, follow walls and cross area boundaries. Record issues with a short image sequence or video and a reproducible camera position for a [before and after comparison](visual-review.md).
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

### Would it work if it were real?

Players notice a broken rule of the real world even when every surface looks good. Good questions for each thing: what holds it, what is it for, and could it do that job from where it is?

- **Held.** A gutter hangs directly below the edge of the tiles, on brackets. A running board and a bumper have arms. Shrubs grow out of earth, not out of paving.
- **Fit for the job.** A mirror shows its glass to the driver. Wipers are long enough for the windscreen. Doors and shutters have room to open and close, so no pipe runs in front of an open shutter.
- **Separate.** Leaves end before a closed window. Curtains hang clear of the flowerpot.
- **Closed.** A house has side walls, a back and boards below the tiles, as far as anyone can look from the ground, also steeply upwards and between two houses.

Whoever built a scene overlooks such faults, even knowing these questions. Two things helped, each where it pays:

**A fresh look.** Give someone who did not build it only pictures from the player's eye and the questions above, without saying what you suspect. In one trial this found six of nine known faults in two minutes, a pipe in front of a shutter among them, and several new ones. A mirror mounted backwards only came up in a second look at the vehicle alone, part by part. So give an important object its own look up close. Wipers that were too short were still missed: where a size decides whether a thing works, calculate it. Check what was found in the scene before changing anything. In a [study of image models](https://arxiv.org/html/2505.15952v2) (read 2027-01-01) false alarms were common.

**A search in the geometry.** [check_scene.py](../scripts/check_scene.py) finds holes, things that pass through each other and moving parts that are blocked. From places where the player can stand it looks in all directions and reports every surface seen from behind, which means a hole. It also reports soft things that pass through solid ones. Export the scene or the part in question and use Blender axes in metres:

```sh
python3 path/to/game-factory/scripts/check_scene.py street.glb --eye=0,-4,1.65 --eye=6,-3,1.65 \
  --ignore leaves --two-sided curtain
python3 path/to/game-factory/scripts/check_scene.py street.glb --soft leaves --ignore ground
python3 path/to/game-factory/scripts/check_scene.py street.glb --turn=shutter@2.65,-.05,0@z@-180
```

The last line swings a shutter around its hinge line and names what it hits. It also lists what the shutter touches from the start: close to the hinge line that is the hinge, farther out something is in the way.

Single looks along an edge can be harmless, so look at the reported place. In one trial the same search counted 172 looks through gaps before the corrections and 7 after them, and 4,130 edges of plants inside solid things before and 16 after. Most of these nobody had pointed out. [check_parts.py](blender.md#check-that-all-parts-hold-together) finds parts that hang in the air.

### Plants and windows seen up close

- **Plants.** Pictures of whole twigs look flat as soon as the player walks past. Trunk, limbs and twigs with single bent leaves, cut as solid geometry without transparency, kept their depth. In one trial about 60,000 leaves with six triangles each held 60 frames per second in a browser on a mid-range desktop card from 2017. Measure on the target device.
- **Windows.** A black pane looks dead by day. Where the player can come close, put a simple room behind the glass: walls, floor, curtains, a lamp, a few pieces of furniture, with light baked into the vertices. For windows out of reach a shader can compute a plain room behind the pane (interior mapping).
- **Shadows that stop in mid-wall** at a fixed distance from the camera come from the seam between two shadow maps. Blend them, give both the same bias, or use one map if the place is small enough.

After a fix, repeat the same walkthrough and check a second angle. When adding detail, compare frame times, memory and loading behavior. Reject improvements to still images that obscure enemies or introduce stutter. Report technical defects, artistic suggestions and unverified hypotheses separately.
