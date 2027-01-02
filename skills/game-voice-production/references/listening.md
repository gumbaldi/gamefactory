# Check voice takes and choose a performance

Use a local word check to narrow a batch. For a main role, a difficult name or a large recording session, listen to the likely faults and compare the best takes in the scene.

| Helper | Use it for | What still needs attention |
|---|---|---|
| [Local speech check](../scripts/check_speech.py) | Flag missing, extra or changed words and clipped edges | A transcript can spell a name correctly even when it sounds wrong. Listen for stress and repeated syllables. |
| A model that accepts audio | Get a second opinion on accent, apparent age, expression, breath and identity | Measure duration, pitch and level from the waveform. A person can judge whether the performance fits in play. |

## Check the words on this computer

Run from the skill folder. Use an approved [private profile](library.md#choose-a-profile) and set `work` to the private folder from that example. Add `--download` to the first speech check if the recognition model is missing.

```sh
scripts/speak --profile "PROFILE NAME" --text "The road is clear." --takes 3 --output "$work/clear.wav" --authorized-reference
python3 scripts/check_speech.py "$work/clear-1.wav" --text "The road is clear." --language en
```

For a batch pass a JSON list of `{"file", "text", "language"}`. A remark is a reason to listen, not a verdict. A foreign name is often only spelled differently, such as “Jaden” for “Jayden”. If a line fails, take another of the takes before changing anything. Several takes cost little, because the model is loaded once.

It needs [faster-whisper](https://github.com/SYSTRAN/faster-whisper) in its own Python environment. Set `GAMEFACTORY_SPEECH_PYTHON` to it.

## Ask a model that hears

If you can open sound files yourself, do that. Otherwise [ask_senses.py](../../game-factory/scripts/ask_senses.py) can send the recordings to an audio model. They leave this computer, so send only voices whose use allows it, and no private reference.

- **Listen blind.** Number the takes, shuffle them and include a known good one. Ask what the listener heard before revealing the intended voice or feeling. Compare the answer with the brief.
- **Leave half a second of silence after each line.** The helper adds this padding so the listener can judge the final consonant. Keep the clean master.
- **Ask for a specific change.** Give the listener the actual controls, such as spoken text, language, temperature, seed, reference or design instruction. Ask for two or three alternatives and the reason for each.
- **Compare with plain retries.** Mix the revised takes with the same number of fresh seeds using the original settings. This shows whether the advice helps more than another take.

Judge room noise and metallic ringing separately from phrasing. Compare the dry reference with new lines to locate the source of a fault. A listener can recognize the speaker yet miss that a question sounds like a statement. Apparent age can vary with both the line and the listener.

## Words that go wrong

Keep the display text and subtitles intact. Adjust the input to Qwen3-TTS Base on a copy. Try one change at a time and listen in context.

- **Same spelling, different meaning.** A short phrase can clarify the meaning. For the metal in “lead pipe”, try “led pipe” in the synthesis copy. A transcript can hide the difference.
- **Names across languages.** Start with the usual spelling in the line's language or automatic mode. Try another seed before changing the spelling. Listen to the surrounding words for an unintended accent.
- **Stress.** Try quotation marks around the important word, a dash after it if a pause fits, or a change in word order. Capitals can alter pronunciation. Compare several takes at matched loudness. If time stretching or pitch shifting distorts the word, render the whole phrase again.

Models with their own marks for stress exist, such as [CosyVoice 3](https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512) with `<strong>` and [Fish Audio S2 Pro](https://huggingface.co/fishaudio/s2-pro) with `[emphasis]` and a license that needs an agreement for commercial use. Both pages read 2027-01-01. Verify language support and licensing before choosing a separate renderer. CosyVoice 3 needs an existing reference for cloning.

## Grow the library in batches

Once the user has agreed to extend the library and to the computing time, this can run on its own.

1. **Plan for difference.** List what the library lacks by sex, age, register, texture, temper and accent. Ten clearly different voices serve a cast better than thirty similar ones.
2. **Design a take per idea** with [VoiceDesign](voice-design.md) and drop the broken ones with the word check. [What shapes a designed voice](#what-shapes-a-designed-voice) saves rounds.
3. **Listen blind.** Classify the voice by what comes through in the sound. Leave any uncertain traits open.
4. **Improve once or twice** with concrete suggestions. If the character is still wrong, change the idea.
5. **Qualify the survivors** on new lines with the chosen dialogue model, Qwen3-TTS Base or VoxCPM2. For an important role, [compare both](casting.md#choose-a-dialogue-model-for-an-important-role). Try every intended language using `--language` and record each result. A voice that is clear in one language can have a strong accent in another.
6. **[Compare neighbours](#shortlist-voices-for-blind-listening).** Mix the closest pairs with known matches and clearly different voices. Keep the more useful voice when two candidates could be mistaken for each other.

Track how many distinct voices each batch adds to the parts of the cast you still need. When a group stops growing, change the line and direction or leave the gap open.

Use a separate database with `--db` and copy only the accepted voices. Each running model takes about 5 GB of memory. Check what is free first, leave room for other programs and [run one process](#synthesis-on-a-busy-computer) if in doubt.

### Shortlist voices for blind listening

After [qualification](library.md#add-a-voice), use the local Qwen3-TTS Base runtime to find nearby voices by sound. Set `TTS_PYTHON` to its Python executable and `work` to the private directory of the trial database.

```sh
"$TTS_PYTHON" scripts/neighbours.py --trial-db "$work/trial.sqlite3" PROFILE_ID ANOTHER_ID
```

For each trial ID this returns the nearest two other profile IDs and cosine scores in each database. Change the count with `--limit`, select the main library with `--db`, or omit `--trial-db` to compare within one library. It reads active profiles with explicitly synthetic demos, uses only the Base speaker encoder and keeps vectors in memory. Use the same trusted Base folder as for dialogue, with a single `model.safetensors` file. Keep IDs and results private.

Use the ranking to select pairs. Even a high similarity threshold can miss confusing voices. Shuffle the same words at matched levels and hide the IDs and scores. Compare likely neighbours in each target language.

### Synthesis on a busy computer

For a small CPU batch on Linux, add `--guarded` to `scripts/speak` or `qwen_cast.py`. Only one guarded command can run per installation. It waits up to 30 minutes for at least 7800 MiB available and low memory pressure, then runs the usual loader with a 7680 MiB address space limit. It stops its own child if available memory falls below 4608 MiB, the system OOM count changes, pressure rises above 4% or the child exceeds 6250 MiB resident or 2450 MiB anonymous memory. It needs Linux pressure reporting. Sampling cannot prevent every spike or see a lower container limit. A long line may hit the limit. After a stop check completed takes and resume with the missing ones.

To compare speed, add `--timing` to either command. Read the JSON lines on standard error in render order. Set aside `load_seconds` and the first warm-up take. Divide total `render_seconds` by total `speech_seconds` over the same remaining lines. For a single take this is `speech_rtf`. The speech estimate spans the first through last active frame, keeping pauses (40 ms RMS window, 10 ms step, 34 dB below peak RMS). Use `audio_seconds` for full playback. Leading and trailing silence can skew a comparison between engines.

### What shapes a designed voice

- **Start with a line the character would actually say.** Give VoiceDesign a short description of the speaker, pitch, breath, roughness, tempo, attack and phrase endings. A neutral announcement can make very different roles sound like presenters.
- **Age and register.** Specify the age in words. For a child, try “eight years old”, “child's voice” and an excited line. Check whether an older voice keeps its age and a low voice keeps its register when speaking unfamiliar text. Use the apparent age in the catalog.
- **Texture and performance.** Listen for a rough edge, breath or low pitch on new dialogue. Base can smooth these out. Convey the mood in the new line. A sigh or laugh in the reference can repeat where it makes little sense.
- **Language and accent.** Design the reference in the character's main language. Try names and a longer sentence in each language. An accent can fade after the opening phrase or carry over into another language. Describe an accent only when the listener hears it.
- **Cast contrast.** Listen to adjacent lines without names on screen. Distinguish similar speakers by pace, register and articulation. Compare again in translation.

Label findings from a model as machine-checked. A person can judge how the voice fits the scene during play.

## Compare dialogue with VoxCPM2

For new roles, use a clean recording from Qwen3-TTS VoiceDesign as the reference. For an important role [compare both dialogue engines](casting.md#choose-a-dialogue-model-for-an-important-role) with the same reference on the same three new lines. The local adapter for [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) (Apache-2.0, about 5 GB, read 2027-01-01) supports two ways to condition speech.

| What you hear | What to try |
|---|---|
| The voice loses its low register or roughness | Compare audio alone with [continuation using the transcript](library.md#add-a-voice). In continuation the reference also sets up the next words. Listen for inherited pauses, accent and a change of pace. |
| The voice sounds hollow or metallic | Listen to the dry reference and both engines on the same sentence. Replace a colored reference before trying to fix every line. |
| Two roles sound alike | Play them in adjacent turns in every intended language. Keep identities easy to follow when delivery changes. |

### Playing a mood

Use the same speaker and words. For Qwen Base compare expressive text with a [performance cue from that character](voice-design.md#separate-identity-from-delivery-when-necessary). For VoxCPM2 try a short [style instruction](library.md#add-a-voice) with the audio-only reference. Continuation can read the direction aloud and the runner rejects that combination.

Judge the intended emotion, its strength and speaker identity separately. Compare panic, anger and whispering against a plain take. A convincing whisper may lose the speaker. If sadness sounds angry, try a quieter delivery and listen again between the surrounding lines.

### Everyday dialogue

For a quick first listen, try Qwen3-TTS Base on a question or narration and VoxCPM2 on anger, panic or a whisper. The best choice depends on the speaker. Play a statement and a question without showing the punctuation. Would the other character know to reply? A question can sound genuine with a falling pitch. Listen to the emphasis and the space left for an answer.
