# Shared voice catalog

Search [voice-catalog.json](voice-catalog.json) by target, observed traits or model before casting. Each trial links to a sampling preset and its generator. The catalog works without a private library. It contains no playable voices.

## How to interpret a trial

- The target describes intent. Only a listening review can establish observed traits. A null value means unknown or unreviewed.
- The reference model created the original conditioning voice when known. The design prompt belongs to that stage. Historical design revisions, seeds and controls are missing. Never infer them from the dialogue generator.
- The included Qwen Base presets use private reference audio and a transcript. They generated new speech with the recorded settings. The seed alone cannot reproduce a speaker. Use the [private library](library.md) for synthesis.
- `languages` tells how native the voice sounded per language, from 0 to 10. A language that is missing was not tried.
- Successful renders count distinct qualified demos grouped by shared target, reference model, prompt and preset. Different private speakers can share one entry. Duration and identity depend on the input. The longer preset raises the token limit and also changes the seed, so these trials cannot isolate either effect.

## Record a reusable result

1. After qualifying a voice, compare its recipe with the existing generators and presets. Copy the exact generator revision, runtime, method, language, seed and effective numeric or boolean settings. Give changed configurations new keys.
2. Append a trial with a stable ID. Record the general target in English. Include the original design prompt only when reusable, English and free of private or project details. Record verified design controls separately. Leave missing values null. Count each demo once.
3. After listening, write concrete observed traits, a rating from 1 (poor match) to 5 (close match) against the target, and a lesson about what worked or failed. Split grouped trials when results differ. Compare one variable at a time on the same line before attributing an effect to a control.
4. Keep names, dialogue, casting decisions and reports in the game project. Keep audio, transcripts, local identifiers, raw reviews and exported bundles private. Review the catalog diff before committing. Never copy a database export into the catalog.
