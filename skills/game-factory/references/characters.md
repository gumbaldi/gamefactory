# Characters, materials and animation

Use with [the Blender workshop](blender.md). Agree on the target gameplay camera, the closest cutscene framing, the action the player must read and the cost of the maximum visible cast. Check the project's style rules and reuse policy before producing anything.

## Establish a recognizable character

1. Draw the line of action, center of mass and support polygon. Block rib cage, pelvis, head and limbs before costume details. Mark shoulder, hip, elbow, knee and ankle pivots on the same front and side views. In a planted pose the apparent weight must be supported. Use an intentional shift of weight to anticipate a lunge.
2. Build the skull and jaw in profile and three-quarter view. Place the eye sockets, cheek planes, nose projection, mouth cylinder and ear attachments before wrinkles. Trace the eyelids around the eyeball. Test open and closed mouth, blink and a character-specific expression. Check lip corners, teeth penetration, gaze convergence and silhouette at the closest distance. Reserve fine facial work for features visible in the selected shots.
3. Block the hand as palm, thumb base and finger arcs. Place the thumb against the grip before shaping the fingers. Test both a relaxed hand and the smallest intended handle. Place costume seams at construction boundaries, compression folds at bends and tension lines toward anchors. Check hair, straps, weapon and clothing against moving joints.
4. Compare at least two relevant views in a neutral pose, an action and the target lighting. Check what distinguishes two characters in silhouette and in grayscale. If identity depends solely on a tiny texture, change shape or spacing before raising texture resolution.

## Generated assets and Meshy

Follow the project's specific provider workflow. Before using a remote service check permission to transfer the inputs, permitted use, costs and stop conditions. When authorization or access is absent, prepare a local reference packet and mark generation pending.

- For [multi-view generation](https://docs.meshy.ai/en/api/multi-image-to-3d), keep subject, pose, scale, framing, handedness and materials consistent. Align head, belt and feet across views. Resolve conflicts in hidden details before submitting. Record service/model, input revisions, options and output ID in the game repository without credentials.
- Inspect untextured geometry, reverse views and internal gaps. Typical failure points include fused fingers, double straps, holes under arms, painted-on features, unwanted floors and disconnected islands. Preserve the raw result. Fix the source views if the whole shape is wrong. Repair local defects in Blender before making more variations.
- Check [rigging suitability](https://docs.meshy.ai/en/api/rigging) against actual anatomy and supported body types. Require a clear limb structure. For unusual anatomy, plan custom bones and weights. Assess the cost of retopology against a clean rebuild. Topology changes can invalidate existing skinning, shape keys and UVs. Recheck all dependent data after edits.

## Accept a generated figure step by step

A proposal for the parts the lists above do not cover.

1. Views: an asymmetric figure needs front, back and both true side views. Choose a pose that fits the rig, such as an A-pose (arms angled down). Match palms, thumbs, hairline and equipment in all views. Check which of the pictures the tool really processes together.
2. Result: also view the textured model from all sides and look for hidden eyes and clothing that passes through the body.
3. Motion: use existing compatible animations where possible. Check shoulder, wrist and knee in several extreme poses, and watch for jumps when standing turns into running. Check whether a physics simulation or an animation moves the figure, and that the motion is not applied twice.
4. In the game: check that the model appears instead of the placeholder. Compare running and looking direction, ground contact and hit areas. For groups, use the intended number and compare frame times with the scene before.

## Motion and transfer

Block anticipation, contact, follow-through and recovery in stepped poses. Check the timing against the gameplay tick of impact. During the support phase, measure the foot against a fixed floor mark in world space. If the planted foot slides, compare clip stride divided by cycle time with actual travel speed. Change playback rate, stride or the movement contract deliberately. Never apply both root movement and gameplay displacement accidentally.

Validate the rest pose, local axes, bone naming, skin influence limits, scale and exported clip ranges. For Godot inspect [retargeting and BoneMap](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html). Equal bone names alone do not ensure matching rest transforms. Check [AnimationTree](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html) blends and interruption. For Three.js inspect the [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) result and [AnimationMixer](https://threejs.org/docs/pages/AnimationMixer.html). Give independently animated characters their own pose state. Run two copies out of phase and remove one without breaking the other. Feed mixer time in seconds. Test a new action halfway through a transition and verify the authoritative event count.

## Diagnose facial rigs and effects

Build a small pose set with a relaxed face, jaw open, closed lips, rounded vowel, smile and blink. Rotate the jaw around its hinge. Check lower teeth and tongue against the jaw and upper teeth against the skull. Inspect the cheek and lip corners in profile. Test poses individually, then combine speech with an asymmetric expression. If only the combination fails, inspect overlapping influences before adding a corrective shape.

1. Mark a visible lip closure, vowel peak and release on the actual recording. Block the main shapes around those events and blend through unstressed sounds. Offset brow, gaze and head intention deliberately. Recheck after retiming the recording and interrupting the line.
2. Isolate bones, shape keys and their combination. When the jaw opens twice, look for the same displacement baked into a shape and driven by a bone. Compare the source and reimported clip at identical times in neutral light. Inspect exported bone transforms, morph weights, interpolation and clip boundaries. Bake unsupported control behavior to the channels the importer actually reads.
3. If the face fails only during an effect, hold pose, camera and lighting fixed. Capture the imported actor with particles off, then with particles, distortion and post-processing enabled separately. Compare projected lip and tooth landmarks against the underlying animated mesh. Stable geometry with displaced pixels points toward rendering. Avoid repainting weights until the isolated pose fails.
4. For a burst, time anticipation, peak and dissipation against the gameplay event. Adjust emission rate, lifetime, velocity spread and opacity separately. Test the closest camera and several overlapping bursts. Inspect transparent overdraw, culling bounds, depth intersections and particles left behind when an emitter is reused. Offer a reduced-motion version with the same readable timing.

Repeat with the final camera and game lighting. Report the first failing combination, frame time, source and imported poses, and a clip through interruption and recovery.

## Materials, lighting and shaders

- Build a neutral comparison scene with identical camera, geometry, environment and exposure. Compare an approved material, a middle-gray reference and the candidate. Rotate the key light. Broad highlight width helps diagnose roughness. An inverted groove suggests normal convention or tangent problems. A color shift affecting every material suggests a shared lighting or color transform.
- Use [Godot StandardMaterial3D or ORM](https://docs.godotengine.org/en/stable/tutorials/3d/standard_material_3d.html) or the project's [Three.js standard material](https://threejs.org/docs/pages/MeshStandardMaterial.html). Verify UV set, channel packing, color interpretation, tiling and normal strength before replacing a standard material with custom code. Test actual mip levels and edge bleed. Compare opaque, cutout and blended options against the intended silhouette, transparency order and shadow costs.
- Isolate a [Godot spatial shader](https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/spatial_shader.html) by outputting an intermediate signal such as remapped normals or UVs in a temporary debug material. Compare world and local transforms on a rotated, mirrored and non-uniformly scaled object. Check depth and shadow behavior after vertex displacement. For WebGPU follow [engine guidance](engine.md) on shader variants.
- Tune [light and shadow](https://docs.godotengine.org/en/stable/tutorials/3d/lights_and_shadows.html) distance, coverage, resolution and bias in that order. For a scene that looks flat as a whole, first follow the [lighting order](art.md#light-a-flat-looking-godot-scene). Inspect contact shadows from near and far, moving thin geometry and shallow light angles. A larger bias can hide acne while making objects float. Keep before/after images of the same view. For combat effects, compare full density and a reduced-motion version with the threat indicator visible throughout.

Deliver the editable source, export, units, origin, rig and clip mapping, material channels, cost at intended multiplicity, import proof, movement capture and remaining acceptance checks. A successful provider job or static portrait establishes only that step.
