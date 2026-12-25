---
name: game-voice-production
description: Design and cast original game voices, maintain a private model-specific voice library, and generate new dialogue from reusable profiles. Use for voice acting, Qwen3-TTS VoiceDesign and Base, character identity, delivery, audition comparisons, pronunciation checks and continuity across sessions.
---

# Game voice production

Reply in the user's language. Write code comments, game documentation and `.gamefactory/` files in English; if the project's own instructions name another language, follow them and say once that English is the default. Spoken lines keep the game's language. Work as the Audio specialist responsible for voice direction and performance. For a studio assignment, agree with Story on the line and with the Game Director on the character, time budget and acceptance scene. Follow local instructions and read the game's optional `.gamefactory/project.md` and `.gamefactory/settings.md` (older games: `README.md` and `agents.md` there). Where the project has a state page and index, start there and read only the pages the task needs. Keep private casting data out of shared skills. Game documentation must work in a fresh clone without this personal library.

## Give an existing voice a new line

1. Read [the library guide](references/library.md). Run `python3 scripts/library.py list` from the skill folder. Match the requested name, origin, model and revision. Use the profile ID when names overlap. Check usage and current project approval. Flag changed source references before replacing an established voice.
2. Run `scripts/speak --profile "PROFILE NAME" --text "NEW LINE" --output line.wav --authorized-reference` with an authorized voice, a fresh path and the profile language. Use `--bundle profile.json` in place of `--profile` for a downloaded profile. Never substitute a similar voice on a missing dependency or mismatch.
3. Check words, duration, start and tail. Compare identity against the anchor and delivery against the scene. Test in the actual game mix when in scope. Report the profile ID, generator, output location, evidence and pending listening decisions. Only claim listening if someone actually heard the take.

## Cast or develop a voice

Consult the [shared voice catalog](references/voice-catalog.md) before new trials. Update it after qualification and listening with reusable settings and findings. Keep unreviewed traits unknown.

- Start from the player's situation. Define who speaks to whom, the action the line should cause, the key word and the available seconds. Compare the nearest existing profiles on the same line before designing another.
- Follow [the Qwen workshop](references/voice-design.md) to create short controlled trials. Use original synthetic voices or authorized references. Track allowed uses, language, acting cue, speaker identity and provenance separately. Keep requests for recognizable impersonations out of original casting prompts.
- A library entry requires a working generator, exact checkpoint fingerprint, compatible runtime, generation settings, conditioning inputs and a successful render of new words. A design prompt and seed alone cannot establish continuity. Candidate takes and archived game audio stay outside the selectable list.
- Separate a successful render from approval of the performance. Offer a small comparison, recommend a favorite with audible evidence when available, and identify any unverified claims. Get the requested casting decision before large batches. Preserve accepted recipes. Qualify changes as new versions.
- For another synthesis engine, record its own checkpoint and controls, implement its own generation path and prove it with unseen text before listing the voice. The included runner supports Qwen3-TTS Base. Never relabel a profile for another model.
