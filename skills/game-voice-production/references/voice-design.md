# Directing original Qwen3-TTS voices

## Choose the control you need

| Goal | Generator and control | Evidence to keep |
|---|---|---|
| Discover a timbre and performance | [VoiceDesign 1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign), text plus instruction | Actual rendered anchor, verbatim instruction, seed, text, settings and checkpoint |
| Speak new lines with an approved voice | [Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base), reference audio plus accurate transcript | Input hashes, language, full recipe and new-line test |
| Compare dialogue delivery | [Qwen3-TTS Base and VoxCPM2](casting.md#choose-a-dialogue-model-for-an-important-role) using the same VoiceDesign recording | Separate recipes and the chosen dialogue profile |

The [official examples](https://github.com/QwenLM/Qwen3-TTS) cover creating a voice, making a clone prompt and reusing that prompt. The following audition procedure is studio practice. Treat acoustic descriptions as hypotheses to test.

## Direct a performance

1. Define three audible contrasts with the nearest cast member. Try register, texture and phrase ending. Avoid a chain of contradictory mood adjectives. Give a listener, distance, stakes, pace, stress and where the energy changes. See [live session direction](https://voiceactingclub.com/livesession/).
2. Write a short anchor that exercises the actual language, consonants, vowels and intended register. Include a believable turn of thought. Keep scene directions out of spoken text. Keep a clean single speaker, no reverb or effects. Use explicit language. Test instruction language as a separate variable with matched text and seeds.
3. Example instruction for an urgent call. “A middle-aged woman with a clear low alto and a slight rasp. Call to a driver across two lanes. Hit the first word hard, take a small breath and keep projecting through the last word. Quick precise consonants. Dry close recording.” For a quieter alternative change only the projection sentence. Test the same pair on two more seeds before attributing a difference to the instruction.
4. Save the best actual performance. A new VoiceDesign request can change identity even when the description is identical. Reuse that recording with the selected dialogue model for continuity. Keep one neutral cue and an energetic cue if both survive comparison. Match each transcript to its own cue including audible restarts and repetitions.
5. Probe with a short command, a restrained sentence with an unfamiliar proper name and a longer line that changes emotional direction. Listen blind against the original and the nearest competing voice. Log exact words, identity, accent, onset, pauses, final consonant, duration and fatigue. Require all critical words and timing. Rank acting only after those checks pass.

## Separate identity from delivery when necessary

First test a single clean cue. Then compare a second performance by the same authorized synthetic character. If one cue holds the voice and another has better acting, try the optional split. Build the transcript-conditioned prompt from the acting cue, extract an x-vector-only prompt from the identity anchor and replace only the first prompt's speaker embedding. Keep the acoustic codes and transcript from the acting cue. See `render` in [profiles.py](../scripts/profiles.py).

This is a version-sensitive experiment using the prompt object's fields. The acting cue can still influence timbre. Compare identity-only, performance-only and split variants on identical unseen words. Reject drift, doubled syllables, inherited breaths or an unconvincing accent. Store each accepted performance variant separately. Effects and breath inserts belong on independent mix tracks.

**Moods of one character** (calm, cheerful, afraid, angry, sad, whispering; two voices, German, heard blind by a model on 2027-01-01):

- An acted cue from a newly designed speaker plays strongly, but sounded like someone else in calm, panic and sadness, even with the speaker embedding of the character.
- Let the character speak strongly written lines through Base, a few takes each, and keep the strongest. That stayed the same person and is the simplest way to a strong mood.
- Such a take as the cue, with the embedding of the character, raised the strength of new lines only slightly, from 4.9 to 5.4 of 10 over twelve lines. It helped most with fear and anger in the rough voice and hardly in the soft one. Without the embedding the rough voice drifted.
- A real whisper did not come out in any way. It stayed a tense low voice.

## Audition the hardest line first

Pick the line, in the game's text language, most likely to expose a flat reading or a break in character. Ask Story what the listener should do, what makes that difficult and what the speaker wants to conceal. Agree with the Game Director on the word that gives it away and the scene in which to judge it. This extends the playable actions in [Performance Direction](https://github.com/calesthio/generative-media-skills/blob/main/skills/production/creative-direction/performance-direction/SKILL.md) (read 2026-12-24).

For example, the group is about to run. Keep them walking so nobody falls. Hide the danger until the word meaning “immediately.” Start low and even, rush into that word with a brief pitch lift, then regain control on the last phrase. A shout throughout loses the attempt to reassure.

Record two dry readings of a different short sentence in the same language with the same authorized voice and wording. Give it a comparable stressed word and room to recover. Read once evenly and once with the turn above. Check that the turn is audible in the cue itself. If it sounds mechanical, retry with one change, such as a shorter pause before the stress. Transcribe each take exactly. VoiceDesign accepts an instruction when creating a cue. In the [Base runner](../scripts/profiles.py), direction is metadata. Editing it alone cannot change the sound.

Render the unseen target three ways with that language selected and the same checkpoint, seed and sampling settings.

| Take | Reference and matching transcript | Speaker embedding |
|---|---|---|
| A | Neutral | From A's cue |
| B | Acted | From B's cue |
| C | Acted, identical to B | From A's cue via the split above |

Match perceived loudness on playback copies and shuffle them under opaque labels. Before revealing the brief, ask a fluent listener what the speaker wants the group to do, what slipped out and where. Compare with the approved identity anchor, then replay each take between the surrounding lines in the game mix. Log separately whether it sounds like the same character, whether the intended feeling comes through and whether the reaction fits the scene. Note the decisive word or timestamp. If B loses identity, check whether C restores it without flattening the turn. If none pass, revise the cue. Without a listener, mark **listening pending** and withhold performance approval.

### Optional fourth take

The [C renderer's 1.7B beta](https://github.com/gabriele-mastrapasqua/qwen3-tts#emotion--expressivity-17b--beta) shows German anger on a preset and Italian examples on a clone. Its [clone recipe](https://github.com/gabriele-mastrapasqua/qwen3-tts/blob/main/docs/emotion-THE-recipe.md) combines steering with a language adapter and an English instruction. The [asset list](https://github.com/gabriele-mastrapasqua/qwen3-tts/blob/main/docs/expressivity-assets.md) includes `german_csp_k6.expr` (all read 2026-12-24). These examples leave German clone identity and word-level timing unverified. Inline switches operate by sentence.

Only add D if a compatible clone of the same authorized voice is available. Use the same target and listening procedure. Record the separate renderer revision, checkpoint, adapter and controls. Treat D as a comparison of complete systems. Keep it outside the Base recipe and library.

## Diagnose the failure before another batch

| Symptom | Controlled trial |
|---|---|
| Pleasant narrator instead of a shout | Give a distant listener and a deadline. Record an urgent cue and compare projection at equal loudness. Gain changes playback level. |
| Metallic sound or apparent room echo across readings | Listen to the unprocessed reference. Compare the same line on both dialogue models. If the coloration follows the reference, choose another dry VoiceDesign recording before trying EQ. |
| Voice changes on each line | Freeze the approved waveform and transcript. Check language, model and seed. Compare a clean neutral anchor with an expressive one. |
| Name reads incorrectly | Keep the display spelling. Try two spoken spellings or word boundaries on the same line. Isolate the disputed consonant and ask a fluent listener. ASR may normalize both to one spelling. See [words that go wrong](listening.md#words-that-go-wrong). |
| The stress falls on the wrong word | Put the word in quotation marks and choose among [several takes](listening.md#words-that-go-wrong). |
| Slow delivery or lost ending | Shorten the script or cue, check the token cap, and listen for a cut-off tail. Trim only confirmed dead gaps. Preserve breaths and stops. |
| Repetition or missing words | Check reference transcription first. Compare a shorter sentence, then one seed change. Test a small repetition penalty change only after these controls. |
| Voice vanishes in combat | Audition dry and in the busiest scene, check competing frequencies, ducking and interruption. Keep the clean master. |

## Sampling and checks

The runner records both talker and subtalker sampling. The starting values in [profiles.py](../scripts/profiles.py) use sampling, top-k 50, top-p 1.0, temperature 0.9 on both stages and a talker repetition penalty of 1.05. The 160-token limit is a short-line budget. Increase it in a new recipe if needed. Hold the subtalker fixed when testing talker temperature. Do not equate a seed with a speaker identifier. Verify accepted changes across unseen lines and multiple seeds.

The technical check rejects non-finite, near-silent and very short output. The writer limits peak to 0.92 and RMS to 0.10 before PCM16 conversion. This does not guarantee perceptual loudness matching. Compare level-matched takes with headphones and in the target mix. Use [independent transcription](listening.md) to flag words for review. It cannot certify accent, emotion or identity. Keep the veto and the reason for rejected takes so the next audition targets the actual problem.
