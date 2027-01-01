# Check and improve voices without a person listening

Two helpers hear different things. Both are offers. Use them where a fault would cost something, such as a main character, a name, or a large batch, and leave the rest to the ear in play.

| Helper | Hears | Does not hear |
|---|---|---|
| [check_speech.py](../scripts/check_speech.py), on this computer and free of charge | Missing, added and clearly wrong words, a cut-off start or end | Accent, stress, a repeated first sound, a word read with the other meaning, age, feeling |
| A model that takes sound, if this agent or a connected one has it | All of the above, and sex, apparent age, accent, feeling, stress and breaths | Exact times and levels. Its words on quality are an opinion |

In a trial with planted faults (2027-01-01, eight German lines, five of them faulty) the recognizer found three and the listening model all five. Neither raised a false alarm.

## Check the words on this computer

```sh
scripts/speak --profile "PROFILE NAME" --text "The road is clear." --takes 3 --output "$work/clear.wav" --authorized-reference
python3 scripts/check_speech.py "$work/clear-1.wav" --text "The road is clear." --language en
```

For a batch pass a JSON list of `{"file", "text", "language"}`. A remark is a reason to listen, not a verdict. A foreign name is often only spelled differently, such as “Jaden” for “Jayden”. If a line fails, take another of the takes before changing anything. Several takes cost little, because the model is loaded once.

It needs [faster-whisper](https://github.com/SYSTRAN/faster-whisper) in its own Python environment. Set `GAMEFACTORY_SPEECH_PYTHON` to it. Add `--download` once to fetch the model.

## Ask a model that hears

If you can open sound files yourself, do that. Otherwise [ask_senses.py](../../game-factory/scripts/ask_senses.py) sends recordings to one. They leave this computer, so send only voices whose use allows it, and no private reference.

- **Ask blind.** Number the takes, mix them, and do not tell what was intended. Ask for sex, apparent age, accent, feeling and faults, then compare with the brief yourself. Include a take you know to be good.
- **Leave half a second of silence after the line.** Without it the model reported cut-off last words that were complete. The script adds it.
- **Ask for changes, not only for a verdict.** Say which controls the generator really has, for example the text it reads, language, temperature, seed, reference, and for a designed voice the instruction. Ask for two or three concrete changes with a reason, as fields. Say what has already failed.
- **Test the advice against luck.** Render the suggestions and as many plain retries with other seeds. Judge them together, blind. In a trial on two misread words four of six suggestions worked and none of six retries did. For stress the advice was less reliable.

Apparent ages repeat within about five years. Measure pitch, length and level instead of asking for them.

## Words that go wrong

What worked with Qwen3-TTS Base in German and English. Keep the display text as it is and change only what the model reads.

- **Same spelling, two words.** The metal “lead” was always read like the verb. “The led pipe” fixed it. In German the verb “modern” (to rot) came out as the adjective. “mohdern” or “módern” fixed it. Look for such words in the script. A transcript shows the expected word either way.
- **English names in German lines.** The normal spelling with the language set to German or to automatic was right in all nine takes of three lines. Invented German spelling such as “Dscheyden” failed every time. If one name fails, try other seeds, then another voice. Some voices carry an accent into the other language.
- **Stress on one word.** Quotation marks around the word worked best, in three of four takes: „roten“. A dash after the word worked too but leaves a pause. Capitals are risky. “NICHT” worked and “ROTEN” became “rotten”. Asterisks did almost nothing. Render four takes and let a listener choose. Often a different word order is the better line.

Raising or stretching a word afterwards sounded distorted.

Models with their own marks for stress exist, such as [CosyVoice 3](https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512) with `<strong>` and [Fish Audio S2 Pro](https://huggingface.co/fishaudio/s2-pro) with `[emphasis]` and a license that needs an agreement for commercial use. Both pages read 2027-01-01. Not tried here, and their effect in German is open.

## Grow the library in batches

Once the user has agreed to extend the library and to the computing time, this can run on its own.

1. **Plan for difference.** List what the library lacks by sex, age, register, texture, temper and accent. Ten clearly different voices serve a cast better than thirty similar ones.
2. **Design a few takes per idea** with [VoiceDesign](voice-design.md) and drop the broken ones with the word check.
3. **Judge blind** what each take sounds like. File it under what is heard, not under what was ordered. In one library two of thirteen voices were heard as the other sex from their description and a “young” one as about fifty.
4. **Improve once or twice** with concrete suggestions. If the character is still wrong, change the idea.
5. **Qualify the survivors** with Base and new lines in every language they should speak, such as German and English. Use `--language` for the second one. A voice that is flawless in one language can have a strong accent in the other. Note the result per language.
6. **Compare neighbours.** Let the listener hear the nearest voices side by side and keep the one that is more useful.

A listening model can say that a voice is clear, native and distinct. Whether it is the right voice for a character shows in the scene. Mark such entries as machine-checked until a person has heard them.
