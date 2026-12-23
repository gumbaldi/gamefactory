---
type: Knowledge Concept
scope: shared
learner_id: null
topic_id: null
title: Music, effects and speech
description: Short listening tests in the game make the choice comparable.
language: en
status: draft
tags: [musik, sfx, tts, audio]
sources:
  - https://github.com/LMMS/lmms
  - https://github.com/musescore/MuseScore
  - https://github.com/surge-synthesizer/surge
  - https://github.com/Ardour/ardour
  - https://github.com/ACE-Step/ACE-Step-1.5
  - https://huggingface.co/facebook/musicgen-small
  - https://www.reddit.com/r/gamedev/comments/1qrynn4/game_sounds_and_music/
  - https://www.reddit.com/r/GameDevelopment/comments/1yc6ij4/help_finding_a_tool_for_creating_sound_effects/
  - https://www.audacityteam.org/
  - https://sfxr.me/
  - https://github.com/OHF-Voice/piper1-gpl
  - https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign
  - https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_audio_samples.html
generated:
  by: OpenAI Codex
  at: 2026-12-21T15:47:22Z
verified: []
last_reviewed: null
freshness: fast-moving
---

# Music, effects and speech

[Overview](../index.md) · Short listening tests in the game make the choice comparable.

## Music

**Start free and open source** with [LMMS](https://github.com/LMMS/lmms) for beats, piano roll and arrangement. For notation and multi-part scores, [MuseScore Studio](https://github.com/musescore/MuseScore); for your own synthesizer sounds, [Surge XT](https://github.com/surge-synthesizer/surge) if the plugin format fits. For many recorded tracks and complex routing, check [Ardour](https://github.com/Ardour/ardour). Free source code does not guarantee a free ready-made download. With a strict zero budget, check the package source in advance.

**Example of adaptive music.** At 120 BPM in 4/4 time, eight bars last 16 seconds. First write bass and pads, then a separately switchable drum track. Export both from the same bar with identical length, including the initial silence. Lay the reverb tail over the loop start. Start both in sync; in combat, raise the drum volume over one bar. Listen to ten loops and three fast state changes for clicks and offsets.

**Generation as an experiment.** Test [ACE-Step 1.5](https://github.com/ACE-Step/ACE-Step-1.5) locally for variants and record computing time and rights per checkpoint. Split the selected draft into editable sections. [MusicGen Small](https://huggingface.co/facebook/musicgen-small) carries CC BY-NC 4.0 for its weights and is ruled out for a commercially oriented standard pipeline. Even with a free DAW, check samples and soundfonts separately. The [GameDev thread from January 2026](https://www.reddit.com/r/gamedev/comments/1qrynn4/game_sounds_and_music/) contains LMMS experiences alongside concerns about rights for streams. A forum report does not prove a concrete rights conflict.

## Effects

The [December thread on sound design](https://www.reddit.com/r/GameDevelopment/comments/1yc6ij4/help_finding_a_tool_for_creating_sound_effects/) recommends, among other things, phone recordings and Audacity. This is especially useful when the game needs its own sounds.

- **Mechanical door.** Record three separate sources with a phone. A key ring provides the latch, a cabinet the movement, a book the impact. Cut in [Audacity](https://www.audacityteam.org/), reduce low background noise, set short fades. Bind movement and impact separately to animation events, so that an interrupted door does not trigger an impact.
- **Footsteps.** Record four variants per surface, match the loudness and avoid direct repetition. With ten quick steps, check for overlap.
- **Retro UI.** Build three related sounds for focus, confirmation and error in [jsfxr](https://sfxr.me/). Save the parameters next to the WAV. Limit repetitions while a key is held.

## German speech

| Need | Route | Check |
|---|---|---|
| Acting and timing | Own or approved recording, Audacity | Constant microphone distance, room tone, two takes per line |
| Many placeholders | [Piper](https://github.com/OHF-Voice/piper1-gpl) locally, choose a German voice | License of the specific voice in the model card, pronunciation of numbers and proper names |
| Designed character voice | [Qwen3-TTS VoiceDesign](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign), then Base with an own approved reference | [Local short samples](../../FIELD_NOTES.md) prove CPU operation. Long dialogues and consistency remain open. |

Produce the comparison sentence „Öffne Tür zwölf. Jetzt!“ (“Open door twelve. Now!”) quietly, neutrally and hectically. After a longer passage, repeat the same sentence. Listen blind for speaker changes, swallowed endings and emotion. Render the audio in advance. For each line, save ID, language, text version, voice, approval and subtitle.

## Mixing and delivery

Keep lossless masters. For [Godot](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_audio_samples.html), first compare short, frequent effects as WAV and long music as Ogg Vorbis. Keep spatial single sources mono at first. Place music, speech, effects and UI on separate buses. Test speech over running music with several hits on headphones and small speakers. When words are obscured, lower the music gently during speech. Check peaks at the master, loop boundaries and decoder load on the target device. The [acceptance check](agents.md) contains a repeatable procedure for this.
