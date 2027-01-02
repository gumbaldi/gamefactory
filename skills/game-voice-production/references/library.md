# Private voice library

For reusable settings and listening findings, see the [shared voice catalog](voice-catalog.md).

Run examples from the skill folder. Use a retained directory on [private storage](../../game-factory/references/documentation.md#manage-temporary-files) for work in progress. Replace `GAME` with the project identifier. On a shared drive choose a private location with `--storage ROOT`. The default library root is `~/.local/share/gamefactory/voices`. Set `GAMEFACTORY_VOICES` to select another library. Catalog operations need Python 3.10+ and SQLite. Synthesis needs the runtime recorded in the profile.

## Choose a profile

```sh
voices=${GAMEFACTORY_VOICES:-"$HOME/.local/share/gamefactory/voices"}
work=$(python3 -B ../game-factory/scripts/scratch.py --private --keep --until "casting is settled" GAME casting) || exit 1
python3 scripts/library.py list
python3 scripts/library.py find low --language German
python3 scripts/library.py find --source-model VoiceDesign --model Base
python3 scripts/library.py page
```

For new casting, `find`, `list` and `page` select profiles whose reference and any separate identity were made directly with Qwen3-TTS VoiceDesign. Either dialogue engine can use an eligible reference. A dialogue render used as a new reference does not qualify, even if its parent came from VoiceDesign.

For an existing role, `list --archive`, `find --archive` and `page --archive` show only excluded profiles. The archive page defaults to `archive.html`. Existing IDs and bundles still work with their original engines. Keep archived references out of new casts.

Open `audition.html` in the private root. Filter by model revision, collection or reference type. Put two profiles in A and B. Compare the same sentence at matched listening levels. Use **Profile** to download a standalone JSON recipe with embedded conditioning audio. **Demo WAV** saves the listening example. The page itself contains every exported reference. Protect it like the database. Keep both out of public hosting and source control.

The **dialogue model** (`model`, `revision`) speaks new lines. The **reference model** made the recording used to condition it. A split profile also has a separate identity recording. The page, profile download, list and search expose these inputs as `source_models`, with a model and revision for each. Older exports may lack this history. A known dialogue model cannot establish who made an unknown recording. Both search filters match part of a name, ignoring case. `--source-model` matches either input.

Browser notes and stars are local to the page and browser. Export reviews before moving or regenerating the page. Import the exported JSON with `python3 scripts/library.py review /path/to/casting-reviews.json` and rebuild the page. This replaces reviews for the included demo IDs. A star is a shortlist preference. Record production approval in the project's own process.

A direction says what was ordered, not what came out. Record what a voice sounds like with `python3 scripts/library.py heard results.json`. `list` and the page show it, and the recipe stays as it is.

```json
[{"id": "PROFILE_ID", "listener": "model, 2027-01-01", "sex": "female", "age": 40,
  "pitch": 190, "character": "low, dry, calm", "native": {"English": 10, "German": 6}, "notes": "Breath before long sentences"}]
```

`native` says how native the voice sounds in each language it was tried in, from 0 to 10. A missing language was not tried. `pitch` is the median in Hz and optional. `library.py find` filters by these fields and returns one JSON object per line with `age` as a number. An age that misses the range by up to five years still counts, since apparent age is an estimate. It matches words in `character`, `notes` and the name, so a few plain words for the character help most.

Cast by this line. If a voice is not what its name or direction promises, correct the entry and design another voice for the original idea.

## Generate new words

```sh
scripts/speak --profile "Night dispatcher A" --text "The road is clear." \
  --output "$work/clear.wav" --authorized-reference
scripts/speak --bundle /path/to/profile.json --text "Stay in your car." \
  --output "$work/stay.wav" --authorized-reference
```

Use an exact ID for ambiguous names. Add `--check` to verify the recipe, checkpoint, dependency versions and input hashes without loading the engine or speaking. A normal render writes only the requested new WAV. Add `--takes 4` for several takes with the seed counted up, repeat `--text` to compare spellings, and use `--language` or `--temperature` for a trial. The files are numbered and the profile stays as it is. Save the profile ID, seed, input text, any pronunciation edits, measured duration and mix changes with the delivery record. Bundle rendering uses an in-memory database and works without the source library.

The Linux launcher expects `runtime/python/bin/python` under the private root. Override with `GAMEFACTORY_TTS_PYTHON`. Elsewhere run `python scripts/profiles.py` with the same options. The profile or bundle selects the engine. A positional checkpoint folder overrides its default. Use trusted local files and match the exact versions in each recipe. Use a writable NUMBA_CACHE_DIR if the runtime is read-only. No model weights or Python packages travel in a profile. Hashes detect accidental changes and do not authenticate the creator.

- **Qwen3-TTS Base** uses `runtime/base` or `GAMEFACTORY_TTS_BASE`, including speech_tokenizer, and a compatible [qwen-tts installation](https://github.com/QwenLM/Qwen3-TTS#quickstart). The tested adapter uses qwen-tts 0.1.1 on CPU with bfloat16, SDPA and three threads.
- **[VoxCPM2](https://huggingface.co/openbmb/VoxCPM2)** uses `runtime/voxcpm2` or `GAMEFACTORY_VOXCPM2`, including the tokenizer and audio decoder. The CPU adapter uses [voxcpm](https://github.com/OpenBMB/VoxCPM) 2.0.3 in the interpreter or under `runtime/voxcpm-2.0.3`, with eight threads by default. It infers the language from the text. Temperature and a separate identity recording are unavailable. Compare [audio alone and continuation with a transcript](listening.md#compare-dialogue-with-voxcpm2) if a voice changes register.

## Add a voice

For an [important role](casting.md#choose-a-dialogue-model-for-an-important-role), use the same private `--db "$work/trial.sqlite3"` for both candidates. Pass it before the action in `library.py` and to each `scripts/speak` or `qwen_cast.py` command. Create or import the authorized Qwen VoiceDesign reference once. Qualify each model on the same new line and use its own profile ID for the other two lines. Before clearing the trial directory, save the chosen profile as a private bundle from the trial listening page and verify it with `scripts/speak --bundle` and `--check` on a new line.

1. Audition original candidates in a compatible VoiceDesign runtime. Set `TTS_PYTHON` to its Python executable and `DESIGN` to its VoiceDesign directory. The [example jobs](auditions.json) hold text and seed fixed. Inspect with `--check` first, then render. Keep the printed take IDs.

```sh
"$TTS_PYTHON" scripts/qwen_cast.py "$DESIGN" references/auditions.json --check
"$TTS_PYTHON" scripts/qwen_cast.py "$DESIGN" references/auditions.json
python3 scripts/library.py inputs
python3 scripts/library.py export TAKE_ID "$work/candidate"
```

2. To reuse an existing Qwen VoiceDesign take, import the WAV and manifest from the export above. For a manually assembled manifest, use the actual generator ID and revision. Never relabel a recording to make it eligible. Other inputs can be imported for historical records. The following example illustrates the format for a direct mono PCM16 design. Replace the revision with the recorded fingerprint.

```json
[{
  "file": "anchor.wav", "origin": "Studio", "profile": "Night dispatcher A",
  "model": "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", "revision": "RECORDED_CHECKPOINT_REVISION",
  "language": "English", "text": "Stop, the bridge is open! Give me ten seconds.",
  "usage": "Authorized for internal synthesis trials only", "status": "Reference"
}]
```

Run `python3 scripts/library.py import /path/to/manifest.json`. Check the words the speaker actually said and use the returned take ID. A candidate may have an imperfect transcript even if the script looks correct.

3. Save a private recipe array as `$work/recipes.json`. Replace TAKE_ID with the selected input. Set `usage` within the permissions for all sources. Optional `identity` takes a second direct VoiceDesign ID for the experimental split described in the [workshop](voice-design.md). The direction is descriptive metadata for the actor. Base receives the audio, transcript, target language, new text and settings.

```json
[{
  "name": "Night dispatcher A", "origin": "Studio", "language": "English",
  "reference": "TAKE_ID", "transcript": "Stop, the bridge is open! Give me ten seconds.",
  "direction": "Dry low alto. Warn a driver, then reassure them.",
  "seed": 7362, "settings": {"max_new_tokens": 160},
  "usage": "Authorized for internal synthesis trials only"
}]
```

4. Use new text common to the comparison. A successful render registers a profile and one demo. Repeating an identical recipe skips it. Generate other lines using the ID. For VoxCPM2 add `--engine voxcpm2` to both qualification commands and replace the Qwen settings above with `{}` for audio alone or `{"continuation": true}` for audio plus transcript. The latter uses the reference as the beginning of the utterance as well as a voice sample.

   If a VoxCPM2 voice needs the same direction on every line, include it in the recipe settings, for example `{"style": "soft, dry rasp, measured pace"}`. The renderer adds the parentheses and sends the cue with each line. Keep the spoken text and transcript free of that cue. The descriptive `direction` field alone has no effect. Use style only with audio alone. The runner rejects style with continuation because the speaker can read the instruction aloud. Check that the voice holds on different sentences before keeping the profile.

```sh
scripts/speak --qualify "$work/recipes.json" --text "Wait for the green light." --check
scripts/speak --qualify "$work/recipes.json" --text "Wait for the green light." --authorized-reference
python3 scripts/library.py page
```

## Versioning

A profile ID covers the recipe, adapter version, audio hashes, local checkpoint fingerprint and runtime fields. The checkpoint digest covers the configuration, text vocabulary and weights in the model and speech tokenizer folders. The ID excludes the demo line. Preserve the pristine inputs. Use the same input IDs and a fresh qualification run for any intentional model, seed, language, cue or settings change. Compare old and new on held-out lines before switching. Back up the database, model files and runtime separately. A fixed seed reduces variation. Different hardware or software can still change output.
