---
name: game-voice-production
description: Design and cast original game voices, maintain a private model-specific voice library, and generate new dialogue from reusable profiles. Use for voice acting, Qwen3-TTS VoiceDesign and Base, VoxCPM2, character identity, delivery, audition comparisons, pronunciation checks and continuity across sessions.
---

# Game voice production

Reply in the user's language. Write code comments, game documentation and `.gamefactory/` files in English; if the project's own instructions name another language, follow them and say once that English is the default. Spoken lines keep the game's language. Work as the Audio specialist responsible for voice direction and performance. For a studio assignment, agree with Story on the line and with the Game Director on the character, time budget and acceptance scene. Follow local instructions and read the game's optional `.gamefactory/project.md` and `.gamefactory/settings.md` (older games: `README.md` and `agents.md` there). Where the project has a state page and index, start there and read only the pages the task needs. Keep private casting data out of shared skills. Game documentation must work in a fresh clone without this personal library.

For new game dialogue verify the approved line, listener, pronunciation, timing and later cue. Before a large recording batch get one [look at the whole script](../game-factory/references/independent-check.md#who-and-when). Listen per scene, not per take. The user hears voices [in play](../game-factory/references/player-feedback.md#what-reaches-the-user) and is asked about a voice only where they wanted to cast it themselves. Say when nobody has listened yet. Return evidence to the Game Director for studio work. Reuse matching reviews and [hand off](../game-factory/WORKFLOW.md#handoff-and-recovery) changed timing to affected scenes and subtitles. Report [problems caused by Gamefactory](../game-factory/references/documentation.md#skill-feedback). Keep private references out of the record.

Use [temporary storage](../game-factory/references/documentation.md#manage-temporary-files) that protects private inputs. Remove disposable renders and caches after use. Preserve authorized references, the library and pending auditions.

## Give an existing voice a new line

1. Read [the library guide](references/library.md). For a new character ask for what you need, for example `python3 scripts/library.py find low rough calm --sex female --age 50-80 --language English`. It returns the few voices that fit, with their ID and how native they sound in each tested language. For a cast character reuse the dialogue model on the voice sheet and the approved private profile or bundle. For library profiles match the ID, origin, model and revision with `python3 scripts/library.py list`. Check usage and current project approval. Flag changed source references before replacing an established voice.
2. Run `scripts/speak --profile "PROFILE NAME" --text "NEW LINE" --output line.wav --authorized-reference` with an authorized voice, a fresh path and the profile language. Use `--bundle profile.json` in place of `--profile` for a downloaded profile. Never substitute a similar voice on a missing dependency or mismatch.
3. Check words, duration, start and tail. [Two helpers](references/listening.md) can do this without a person, one of them free on this computer. Compare identity against the anchor and delivery against the scene. Test in the actual game mix when in scope. Report the profile ID, generator, output location, evidence and pending listening decisions. Only claim listening if someone actually heard the take.

## Cast or develop a voice

Use only Qwen3-TTS VoiceDesign for new voice references. Qwen3-TTS Base and VoxCPM2 speak the dialogue. Follow [casting and qualification](references/casting.md) before creating candidates, listing a voice or starting a batch. For an important role, [compare both dialogue models on three lines](references/casting.md#choose-a-dialogue-model-for-an-important-role). Keep unreviewed takes separate from approved profiles. To judge many voices, improve them or [extend the library in batches](references/listening.md#grow-the-library-in-batches), use a model that hears.
