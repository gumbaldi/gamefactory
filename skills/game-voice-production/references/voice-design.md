# Directing original Qwen3-TTS voices

## Choose the control you need

| Goal | Generator and control | Evidence to keep |
|---|---|---|
| Discover a timbre and performance | [VoiceDesign 1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign), text plus instruction | Actual rendered anchor, verbatim instruction, seed, text, settings and checkpoint |
| Speak new lines with an approved voice | [Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base), reference audio plus accurate transcript | Input hashes, language, full recipe and new-line test |
| Compare built-in speakers | [CustomVoice](https://github.com/QwenLM/Qwen3-TTS#customvoice), supported speaker and model-specific instruction | Separate experiment requiring its own adapter before catalog use |

The [official examples](https://github.com/QwenLM/Qwen3-TTS) cover creating a voice, making a clone prompt and reusing that prompt. The following audition procedure is studio practice. Treat acoustic descriptions as hypotheses to test.

## Direct a performance

1. Define three audible contrasts with the nearest cast member. Try register, texture and phrase ending. Avoid a chain of contradictory mood adjectives. Give a listener, distance, stakes, pace, stress and where the energy changes. See [live session direction](https://voiceactingclub.com/livesession/).
2. Write a short anchor that exercises the actual language, consonants, vowels and intended register. Include a believable turn of thought. Keep scene directions out of spoken text. Keep a clean single speaker, no reverb or effects. Use explicit language. Test instruction language as a separate variable with matched text and seeds.
3. Example instruction for an urgent call. “A middle-aged woman with a clear low alto and a slight rasp. Call to a driver across two lanes. Hit the first word hard, take a small breath and keep projecting through the last word. Quick precise consonants. Dry close recording.” For a quieter alternative change only the projection sentence. Test the same pair on two more seeds before attributing a difference to the instruction.
4. Save the best actual performance. A new VoiceDesign request can change identity even when the description is identical. Use Base for continuity. Keep one neutral cue and an energetic cue if both survive comparison. Match each transcript to its own cue including audible restarts and repetitions.
5. Probe with a short command, a restrained sentence with an unfamiliar proper name and a longer line that changes emotional direction. Listen blind against the original and the nearest competing voice. Log exact words, identity, accent, onset, pauses, final consonant, duration and fatigue. Require all critical words and timing. Rank acting only after those checks pass.

## Separate identity from delivery when necessary

First test a single clean cue. Then compare a second performance by the same authorized synthetic character. If one cue holds the voice and another has better acting, try the optional split. Build the transcript-conditioned prompt from the acting cue, extract an x-vector-only prompt from the identity anchor and replace only the first prompt's speaker embedding. Keep the acoustic codes and transcript from the acting cue. See `render` in [profiles.py](../scripts/profiles.py).

This is a version-sensitive experiment using the prompt object's fields. The acting cue can still influence timbre. Compare identity-only, performance-only and split variants on identical unseen words. Reject drift, doubled syllables, inherited breaths or an unconvincing accent. Store each accepted performance variant separately. Effects and breath inserts belong on independent mix tracks.

## Diagnose the failure before another batch

| Symptom | Controlled trial |
|---|---|
| Pleasant narrator instead of a shout | Give a distant listener and a deadline. Record an urgent cue and compare projection at equal loudness. Gain changes playback level. |
| Voice changes on each line | Freeze the approved waveform and transcript. Check language, model and seed. Compare a clean neutral anchor with an expressive one. |
| Name reads incorrectly | Keep the display spelling. Try two spoken spellings or word boundaries on the same line. Isolate the disputed consonant and ask a fluent listener. ASR may normalize both to one spelling. |
| Slow delivery or lost ending | Shorten the script or cue, check the token cap, and listen for a cut-off tail. Trim only confirmed dead gaps. Preserve breaths and stops. |
| Repetition or missing words | Check reference transcription first. Compare a shorter sentence, then one seed change. Test a small repetition penalty change only after these controls. |
| Voice vanishes in combat | Audition dry and in the busiest scene, check competing frequencies, ducking and interruption. Keep the clean master. |

## Sampling and checks

The runner records both talker and subtalker sampling. The starting values in [profiles.py](../scripts/profiles.py) use sampling, top-k 50, top-p 1.0, temperature 0.9 on both stages and a talker repetition penalty of 1.05. The 160-token limit is a short-line budget. Increase it in a new recipe if needed. Hold the subtalker fixed when testing talker temperature. Do not equate a seed with a speaker identifier. Verify accepted changes across unseen lines and multiple seeds.

The technical check rejects non-finite, near-silent and very short output. The writer limits peak to 0.92 and RMS to 0.10 before PCM16 conversion. This does not guarantee perceptual loudness matching. Compare level-matched takes with headphones and in the target mix. Use independent transcription to flag words for review. It cannot certify accent, emotion or identity. Keep the veto and the reason for rejected takes so the next audition targets the actual problem.
