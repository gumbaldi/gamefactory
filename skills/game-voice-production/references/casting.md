# Cast or develop a voice

Consult the [shared voice catalog](voice-catalog.md) before new trials. After qualification and listening, propose reusable settings and findings. Update the shared catalog only with explicit write scope. Keep unreviewed traits unknown.

- For new roles, use only direct Qwen3-TTS VoiceDesign recordings for the speaker and any separate performance cue. Ask for one speaker on a close, dry microphone. Reject metallic ringing or audible room reflections in the reference. If a voice is missing, design it there or leave the gap open. Keep archived profiles for continuity with existing roles.
- Start from the player's situation. Define who speaks to whom, the action the line should cause, the key word and the available seconds. Compare the nearest existing profiles on the same line before designing another.
- Follow [the Qwen workshop](voice-design.md) to create short controlled trials. Use original synthetic voices or authorized references. Track allowed uses, language, acting cue, speaker identity and provenance separately. Keep requests for recognizable impersonations out of original casting prompts.
- A library entry requires a working generator, exact checkpoint fingerprint, compatible runtime, generation settings, conditioning inputs and a successful render of new words. A design prompt and seed alone cannot establish continuity. Candidate takes and archived game audio stay outside the selectable list.
- Separate a successful render from approval of the performance. Offer a small comparison, recommend a favorite with audible evidence when available, and identify any unverified claims. Get the requested casting decision before large batches. Preserve accepted recipes. Qualify changes as new versions.
- For another synthesis engine, record its own checkpoint and controls, implement its own generation path and prove it with unseen text before listing the voice. The included runner supports Qwen3-TTS Base and VoxCPM2. Never relabel a profile for another model.

## Choose a dialogue model for an important role

When casting or recasting an important character, take the strongest authorized VoiceDesign reference and compare **Qwen3-TTS Base** and **VoxCPM2** on three lines from the role. Use the same speaker recording, language and spoken words for both. Pick lines the reference does not contain. Start with the hardest of the three.

| Line | Listen for |
|---|---|
| An ordinary statement | Does the voice sound at ease, with the right word stressed and room for the reply? |
| A genuine question | Without seeing the punctuation, can you tell what the speaker wants to know? Listen to the phrasing and the ending. |
| An emotional reaction | Does the intended feeling come through while the character still sounds like the same person? |

Use [separate recipes](library.md#add-a-voice) for the same reference. Keep trial profiles in a private test database. Give Base the exact transcript. For VoxCPM2 start with the audio alone. Reuse matching takes. If a model is unavailable, say which comparison remains open.

For the reaction, give both models the same dramatic intent. Base can use an [acted cue from the same character](voice-design.md#separate-identity-from-delivery-when-necessary). Its direction field alone has no effect. With a plain VoxCPM2 audio reference, try a short direction in parentheses before the spoken text, for example `(breathless, panicking)Pull me up!` Keep the direction out of subtitles and check that it stays unspoken. Avoid inline directions in continuation mode, where they can become part of the speech.

Match playback loudness and shuffle each pair. Listen against the reference and judge the three lines together. Give the most weight to what the character does in the game. For [everyday dialogue](listening.md#everyday-dialogue), listen for the word that invites a response. Choose one dialogue model for the role, even when another model wins a single line.

On the character's voice sheet record the chosen dialogue model, revision and the audible reason for the choice. Keep the exact qualified profile ID in the private casting record. Use that profile across scenes and moods. Reopen the choice only when the casting decision changes.
