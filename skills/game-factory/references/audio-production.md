# Audio production, performance and integration

Start with the exact scene, duration window, player decision and competing sounds. Consult [Audio tool practice](tools.md#audio) for LMMS, Audacity and Godot operations. The `audio-design` [outside guide](tools.md#outside-guides) goes deeper. Keep original sessions and lossless masters separate from runtime assets. Before you generate or order a sound, music or a voice, [describe it](descriptions.md).

## Voice direction and Qwen3-TTS

Which speech tool: [free tools](free-tools.md#speech). For a casting or dialogue assignment, use game-voice-production when available. Identify the generator and profile before recording. Verify a new line with the exact checkpoint, reference inputs and settings. Give Story the text and pronunciation decisions, and the Game Director a playable comparison with profile IDs and any listening checks still open. Keep personal library paths out of game documentation.

For a recurring speaker, [trace the actual playback paths](acceptance.md#inspect-each-use) across the build before claiming voice consistency.

**One line with an approved voice.** Reuse the authorized profile and settings. Check the [script and line](../WORKFLOW.md) on their actual revisions. Record a whole scene or batch together. Check words, length and errors for the batch, then hear the scene once in the game. The user hears it in play and does not approve single takes. Reopen casting only if the voice decision changes.

**Casting and system checks.** Use the relevant steps for a new profile, changed generator or runtime system. Use only direct Qwen3-TTS VoiceDesign recordings as new voice references. When casting an important role, compare Qwen3-TTS Base and VoxCPM2 on the same reference speaking a statement, a genuine question and an emotional reaction. Use these lines as part of the evaluation below. Record the chosen dialogue model, revision and reason on the character's voice sheet. Reuse the chosen profile across scenes.

1. Create a voice sheet per character. Record desired age impression, register, texture, accent, rhythm, default energy, emotional range, articulation and contrasts with the rest of the cast. Use an original voice or an authorized reference. Record provenance, approved uses and any transfer restrictions. Never treat a public recording as permission.
2. Direct an action toward a listener. For example, “warn your partner across a noisy room before the gate shuts” gives a playable intention. Mark the stressed word, breath, pace, intended final syllable and time window. Distinguish intensity from playback gain. Compare equal-loudness takes and listen for a natural finish.
3. Check installed model, language, dependency revision, available memory and expected latency. With [VoiceDesign](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign), use the local workflow for an original short voice sample. Change one aspect of the direction per variation. Choose a clean approved reference only after hearing contrasting lines. Avoid a full batch until the anchor is accepted.
4. With authorized audio and [Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base), use the [project API examples](https://github.com/QwenLM/Qwen3-TTS) matching the installed version. For transcript-conditioned synthesis, match `ref_text` exactly to `ref_audio`. Check the returned sample rate. Compare embedding-only generation separately if used. Keep voice ID, reference revision, normalized line, model revision, language and synthesis settings in the cache identity. Never put private recordings or actual secrets in the shared skill.
5. Produce a small evaluation set with a short reaction, quiet explanation, urgent call, difficult proper name and interrupted sentence. Randomize comparable takes for listening. Also render one short command, such as "Open door twelve. Now!" in the game's language, quietly, neutrally and hectically, and repeat it after a longer passage. Check omissions, added words, pronunciation, identity drift, strained sibilants, onset and ending. A transcription check only confirms the word sequence, and a small speech-to-text model can mishear; judge expression, role and intelligibility by ear in the game. Spelled-out laughter can sound artificial. To compare deliveries, shorten pauses or change tempo without changing pitch. Evaluate after encoding and under gameplay noise. Mark synthetic takes and separate timing validation from artistic approval. Render pre-produced speech in advance. For each line keep ID, language, text version, voice, approval and subtitle.
6. For runtime synthesis measure queue, synthesis, delivery and playback start separately. Define behavior for a late line, cancelled scene and missing service. Verify that a stale response cannot interrupt the current speaker. Test simultaneous requests, repeated text from different characters, offline behavior and subtitle timing. For mouth animation check visible closures and prominent vowels against the actual audio, including playback speed changes and interruption.

## Music and effects

Respect the user's choice and the project's production method. Keep [character voices](#voice-direction-and-qwen3-tts) on the established voice workflow.

For new effects, ambience and original instrumental music, prefer built-in audio generation only when the active ChatGPT subscription covers the work at no extra charge and the current session can generate and retrieve the requested audio. Check access before submitting.

If coverage or access is missing or uncertain, continue with suitable [local tools](free-tools.md#music-and-sound) or [installed scripts](tools.md#installed-outside-tools). Use recordings or synthesis for effects and ambience, and editable arrangements for music. Get consent before any purchase, paid API call or installation. After submission, follow the service's recovery rules. Never switch tools to bypass a block or duplicate an unresolved order.

Check the audible onset and ending against the brief, including any silence inside the file. Listen across repeated loop boundaries and recheck any edits in play.

- Compose a compact motif that leaves frequency and rhythmic space for interaction cues. Develop intensity through harmony, register, instrumentation, rhythm and silence. Test whether a stripped arrangement is still recognizable. Identify the point where a repeated cue becomes distracting.
- For vertical mixing align stems to the same grid and export length. For horizontal transitions mark entry, exit, bridge, tail and emergency cut. Exercise slow and rapid alternation, victory during danger, pause, restart and silence. Check phase and balance in mono before final stereo placement.
- For effects, match the transient to the impact frame, body to mass and tail to space. Compare near and distant perspectives. Use a small controlled variant pool and inspect the extreme combinations. Bound simultaneous voices. A critical warning must remain identifiable over a dense burst of ordinary impacts.
- When comparing effects, ask a listener what they picture before revealing the brief. For physical sounds, follow up on movement, weight and surroundings. Judge sound quality and the fit to the scene separately.
- Compare the loudest overlap at fixed levels, then test independent volume controls, dialogue ducking and recovery. Check peak clipping, summing, fatigue, repeated starts and silent gaps after interruption. Document target levels in the project's chosen units. A loudness target belongs to the whole mix. Avoid universal loudness targets for every asset.

## Record effects

A [forum thread on sound design](https://www.reddit.com/r/GameDevelopment/comments/1yc6ij4/help_finding_a_tool_for_creating_sound_effects/) (read 2026-12-21) recommends, among other things, phone recordings and [Audacity](https://www.audacityteam.org/). That helps most when the game needs its own sounds. Proposals:

- **Mechanical door.** Record three sources: a key ring for the latch, a cabinet for the movement, a book for the impact. Cut, reduce low background noise, set short fades. Bind movement and impact to separate animation events, so that an interrupted door plays no impact.
- **Footsteps.** Four variants per surface, same loudness, no direct repeat. Take ten quick steps and listen for overlap.
- **Retro interface.** Three related sounds for focus, confirm and error in [jsfxr](https://sfxr.me/). Save the settings next to the sound file. Limit repeats while a key is held.

## Layer a loop for calm and combat

At 120 beats per minute in 4/4 time, eight bars last 16 seconds. Write bass and pads first, then a drum track that can be switched on its own. Export both from the same bar with the same length, including the silence at the start, and lay the reverb tail over the loop start. Start both in sync; in combat raise the drums over one bar. Listen to ten loops and three fast changes of state for clicks and drift.

## Arrange a motif around a warning

Sketch a two-bar phrase in 4/4. Try three short attacks on beats one, two and the offbeat after two, then a sustained answer in the second bar. Preserve the opening rhythm while changing the last interval for uncertainty or resolution. For danger, shorten the bass pattern and add a counter-rhythm in the gaps. Mute each layer in turn. Keep a change only if it clarifies the state without obscuring a cue.

At 120 quarter notes per minute, two bars last four seconds. At 48 kHz that is 192,000 sample frames before any separate tail. Compare the loop seam, a late transition request and a rapid reversal. Schedule musical changes on the chosen subdivision when delay is acceptable. A time-critical warning starts with the event. Test it against every strong accent and the transition itself.

## Separate spatial loss from masking

Use one listener pose, fixed source distance and a repeated action. Record the isolated warning, music and master output. Cross wall present or absent with score on or off. Keep the listener, source, gains and cue timing fixed across the four runs.

| First failing case | Inspect | Change one thing |
|---|---|---|
| Open space, music off | Source, listener, attenuation curve, voice limit and bus routing | Solo the source and sweep distance |
| Wall only | Occlusion rule, filter, portal state and reflected sound | Bypass the obstruction treatment, then walk through the doorway and back |
| Music only | Competing attacks, register and sustained energy | Remove one instrument, leave a rhythmic gap or move its register |
| Both together | Remaining cue bandwidth and worst overlap | Compare a short music reduction with a clearer transient at matched playback levels |

Distance falloff and obstruction are separate decisions. For [Godot spatial sound](https://docs.godotengine.org/en/4.5/classes/class_audiostreamplayer3d.html), check source scale, attenuation and listener orientation before tuning a project-specific wall effect. Rotate in place to check direction. Cross a room boundary slowly and rapidly to catch abrupt reverb or filter changes.

If using a [sidechain compressor](https://docs.godotengine.org/en/4.5/classes/class_audioeffectcompressor.html), put it on the bus to be reduced and use the priority cue as the detector. Tune attack against the first audible warning and release against the next phrase. Compare bypassed and processed takes. Check for pumping, stacked gain reductions, clipping and a mix left quiet after cancellation. Verify warning identity and direction before the last successful response in stereo and mono. Coordinate [visual alternatives](interaction.md#match-the-information-and-time-to-act) for information lost in the downmix.

## Browser playback

Use a user gesture to unlock playback where required, check [AudioContext state and resume](https://developer.mozilla.org/en-US/docs/Web/API/AudioContext/resume) and handle failure visibly. Cache decoded buffers when appropriate. Create a fresh [AudioBufferSourceNode](https://developer.mozilla.org/en-US/docs/Web/API/AudioBufferSourceNode) for each play. Route through named gain stages. Schedule short gain ramps to avoid clicks, stop superseded sources, and ignore old end callbacks using the playback identity. Exercise tab suspension and return, rapid speaker changes and device changes. See [Web Audio best practices](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API/Best_practices).

Deliver a cue sheet with trigger, line or cue ID, priority, interruption rule, source revision, runtime format, duration and evidence. Provide an in-context listening sample when authorized. Without listening access leave tone, intelligibility and musical quality explicitly open.
