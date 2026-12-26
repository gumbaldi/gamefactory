# Interface, accessibility, and audio

## UX and interaction design

Use the [interaction guide](interaction.md) for focus recovery, device loss, remapping, timed cues and changes of language during play.

Map the path from intention to action, including wrong turns, cancellation, and recovery. Use a paper prototype or an interactive engine scene. Deliver state and focus sequences for mouse, keyboard, controller, or touch as appropriate for the device. Check unaided discovery, device switching, and return to the previous context.

## UI and HUD

Prioritize player information by urgency and where players look. Separate static design from dynamic values. Use existing project components, Inkscape, or the engine layout system. Give the UI programmer scalable elements, state variants, and data bindings. Check the longest text, missing data, focus, disabled controls, and simultaneous warnings during gameplay.

## Accessibility

Identify essential information or actions that depend solely on color, sound, rapid presses, or movement. Use binding profiles, contrast checks, captions, and reduced motion options. Provide an alternative that communicates the same information in time to act. Test the full path from settings to the core action. Track outstanding checks with affected players separately.

## Localization

Maintain terminology, context, plural forms, placeholders, and language-specific speech durations in project catalogs using tools such as gettext or Weblate. Deliver translations with stable keys and flagged questions. Test pseudolocalization, missing glyphs, text expansion, fallback, and the actual scene context. Flag pending native-speaker review.

## Music and composition

Develop an original motif, harmonic variations, and transitions for calm, danger, and resolution. Use LMMS, Ardour, or the existing digital audio workstation. Deliver the project, individual tracks, tempo, meter, loop points, and transition table. Test several loops, abrupt state changes, and room for dialogue. Assess listening fatigue over an extended session.

## Sound design and Foley

Connect material, distance, and gameplay meaning. Layer original recordings or synthesized sounds in Audacity or Ardour, separating attack and decay. Deliver variants with event names, levels, spatial behavior, and repetition limits. Check rapid sequences, distance, mono playback, and possible confusion with important warnings.

## Voice direction

Turn dialogue IDs into a recording list with situation, relationship, intent, pronunciation, time window, and the next line. Use a table and a synchronized visual reference. For casting request a reference take and focused variation per character. For an approved voice use the [single-line procedure](audio-production.md#voice-direction-and-qwen3-tts). Compare at matched levels in the scene mix. Deliver the selected takes, reasons, and specific pickup notes.

## Voice acting

Keep a separate voice profile for each character. One Audio agent can cover multiple characters or alternatives. Work out breath groups, subtext, emphasis, pauses, and changes in intensity. Deliver a performance script with marked alternatives. When an authorized voice tool or supplied recordings are available, also provide clearly named takes with provenance and permitted uses. Label synthetic samples. Without audio, listening approval remains open. Check consistency across lines, timing, and intelligibility against gameplay sounds.

## Audio programming and mixing

Map events to buses, spatial sources, priorities, ducking, and transitions in the engine mixer or existing middleware. Deliver the mapping, state changes, and diagnostic log. Test nested interruptions, pause, loading, and rapid retriggering. Verify event counts and the actual recording separately. Music must leave warnings audible and return to the intended level when dialogue ends. For bus layout, ducking and loudness see [Godot for the mix](tools.md#godot-for-the-mix); the `audio-design` [outside guide](tools.md#outside-guides) goes deeper.
