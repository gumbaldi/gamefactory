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

In these trials, estimates of apparent age usually varied by about five years for the same recording. A change of line could shift the estimate much further. Measure pitch, length and level instead of asking for them.

**Listen separately for recording quality and delivery.** In a blind German trial on 2027-01-02, a listening model rated both naturalness and speaker match at 9/10 for one voice. Asked specifically about room sound and whether the question invited an answer, it heard a slightly hollow sound and a statement-like ending. Compare the reference with the new lines to hear where a fault first appears.

## Words that go wrong

What worked with Qwen3-TTS Base in German and English. Keep the display text as it is and change only what the model reads.

- **Same spelling, two words.** The metal “lead” was always read like the verb. “The led pipe” fixed it. In German the verb “modern” (to rot) came out as the adjective. “mohdern” or “módern” fixed it. Look for such words in the script. A transcript shows the expected word either way.
- **English names in German lines.** The normal spelling with the language set to German or to automatic was right in all nine takes of three lines. Invented German spelling such as “Dscheyden” failed every time. If one name fails, try other seeds, then another voice. Some voices carry an accent into the other language.
- **Stress on one word.** Quotation marks around the word worked best, in three of four takes: „roten“. A dash after the word worked too but leaves a pause. Capitals are risky. “NICHT” worked and “ROTEN” became “rotten”. Asterisks did almost nothing. Render four takes and let a listener choose. Often a different word order is the better line.

Raising or stretching a word afterwards sounded distorted.

Models with their own marks for stress exist, such as [CosyVoice 3](https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512) with `<strong>` and [Fish Audio S2 Pro](https://huggingface.co/fishaudio/s2-pro) with `[emphasis]` and a license that needs an agreement for commercial use. Both pages read 2027-01-01. Not tried here, and their effect in German is open. CosyVoice 3 clones a voice and does not design one, so it cannot supply a kind of voice that has no reference yet.

## Grow the library in batches

Once the user has agreed to extend the library and to the computing time, this can run on its own.

1. **Plan for difference.** List what the library lacks by sex, age, register, texture, temper and accent. Ten clearly different voices serve a cast better than thirty similar ones.
2. **Design a take per idea** with [VoiceDesign](voice-design.md) and drop the broken ones with the word check. [What shapes a designed voice](#what-shapes-a-designed-voice) saves rounds.
3. **Judge blind** what each take sounds like. File it under what is heard, not under what was ordered. In one library two of thirteen voices were heard as the other sex from their description and a “young” one as about fifty.
4. **Improve once or twice** with concrete suggestions. If the character is still wrong, change the idea.
5. **Qualify the survivors** on new lines with the chosen dialogue model, Qwen3-TTS Base or VoxCPM2. For an important role, [compare both](casting.md#choose-a-dialogue-model-for-an-important-role). Try every intended language using `--language` and record each result. A voice that is flawless in one language can have a strong accent in another.
6. **[Compare neighbours](#shortlist-voices-for-blind-listening).** Let the listener hear the nearest voices side by side and keep the one that is more useful. In one library different people were as close as one person in two moods. Heard in pairs and mixed with known pairs, the same voice got 8 to 10 of 10 and a man against a woman 0 or 1.

Watch the yield. Five batches of forty ideas with one generator gave 27, 22, 24, 21 and 18 new voices, and in the last one only four of sixteen women were new. When a group you need stops growing, try a different line and direction in VoiceDesign or leave that gap open.

Work in a separate database with `--db` and copy only the accepted voices. Each running model takes about 5 GB of memory. Check what is free first, leave room for other programs and [run one process](#synthesis-on-a-busy-computer) if in doubt. Two at once on a busy 16 GB computer were slower and were ended by the system.

### Shortlist voices for blind listening

After [qualification](library.md#add-a-voice), use the local Qwen Base runtime to find likely neighbours by sound.

```sh
"$TTS_PYTHON" scripts/neighbours.py --trial-db "$work/trial.sqlite3" PROFILE_ID ANOTHER_ID
```

For each trial ID this returns the nearest two other profile IDs and cosine scores in each database. Change the count with `--limit`, select the main library with `--db`, or omit `--trial-db` to compare within one library. It reads active profiles with explicitly synthetic demos, uses only the Base speaker encoder and keeps vectors in memory. Use the same trusted Base folder as for dialogue, with a single `model.safetensors` file. Keep IDs and results private.

Use the ranking to pick pairs. In a blind trial a model rated two voices 9/10 for sounding alike even though a cosine cutoff of 0.98 would have missed the pair. Compare the same words at matched levels, shuffle the clips, mix in known pairs and hide the IDs and scores from the listener. Only a listening comparison can tell whether a player could confuse the two.

### Synthesis on a busy computer

For a small CPU batch on Linux, add `--guarded` to `scripts/speak` or `qwen_cast.py`. Only one guarded command can run per installation. It waits up to 30 minutes for at least 7800 MiB available and low memory pressure, then runs the usual loader with a 7680 MiB address space limit. It stops its own child if available memory falls below 4608 MiB, the system OOM count changes, pressure rises above 4% or the child exceeds 6250 MiB resident or 2450 MiB anonymous memory. It needs Linux pressure reporting. Sampling cannot prevent every spike or see a lower container limit. A long line may hit the limit. After a stop check completed takes and resume with the missing ones.

To compare speed, add `--timing` to either command. Read the JSON lines on standard error in render order. Set aside `load_seconds` and the first warm-up take. Divide total `render_seconds` by total `speech_seconds` over the same remaining lines. For a single take this is `speech_rtf`. The speech estimate spans the first through last active frame, keeping pauses (40 ms RMS window, 10 ms step, 34 dB below peak RMS). Use `audio_seconds` for full playback. In one eight-line comparison, counting the silence around the words made one engine appear 26% slower even though their times per second of speech were close.

### What shapes a designed voice

From 66 takes of 22 ideas with Qwen3-TTS VoiceDesign 1.7B in German (2027-01-01), heard blind by a model:

- **The line matters more than the instruction.** A neutral announcement made almost every voice sound like a pleasant announcer. A line the character would really say raised distinctness from 4.8 to 6.5 of 10 in ten failed voices. A better instruction with the neutral line gave 4.4 and plain retries 3.8.
- **Sex came out right** in all 22 first takes, when the instruction began with “A woman of …” or “A man of …”.
- **Age is pulled towards 25 to 45.** An ordered 74 was heard as 32. In-character lines and an instruction in Chinese reached the late fifties at best, and turned a grandmother into a man twice. File a voice under its apparent age on new lines. If no VoiceDesign reference keeps the age the role needs, leave the gap open.
- **Children** failed with “a boy of ten” and worked with “eight years old”, “child's voice” and an excited line about climbing. Small boys and girls sound alike.
- **Describe sound, not biography:** pitch, breath, roughness, tempo, attack, phrase endings.
- **A designed voice calms down once Base speaks new lines.** Plain text brought every voice closer to a normal reading. A child of seven became a teenager, and a grown woman in English. Describe the voice by its new lines, not by the reference, and write lines in character.
- **Acted states do not last.** Drunk, sobbing, stammering, hissing, a blocked nose or a machine voice was ordered, sometimes audible in the reference and gone in plain new lines. Over 115 voices distinctness fell from 5.9 to 4.6. Choose a voice for its pitch, roughness and breath, and write the state into each line.
- **Deep and rough women are missing.** In a batch of twenty women thirteen were ordered low or medium-low, most of them rough. None came below 175 Hz in new lines, and most came back airy, smooth or bright.
- **English from a German reference** was clean in seven of nineteen accepted voices, slightly foreign in six and clearly German in six. Words were right in all of them.
- **An English reference gives clean English,** but the voice then mostly has an accent in German, in twelve of fourteen voices. Choose the reference in the language the character speaks most.
- **Regional accents do not arrive.** Scottish, Irish, Welsh, London, Australian, Jamaican and Indian English were ordered, and a model heard General American every time. Bavarian and Viennese became Standard German. Berlin dialect written into the line was heard in the reference and was gone in new lines. Do not name a voice after an accent nobody has heard.
- **Women and children end up alike more often than men.** In a batch of forty, nine of eleven lookalikes were women or girls. Exaggerated characters stood out most.
- Laughs and sighs in the reference come back in later lines. Keep them out unless they belong to the character.

A listening model can say that a voice is clear, native and distinct. Whether it is the right voice for a character shows in the scene. Mark such entries as machine-checked until a person has heard them.

## What changed with VoxCPM2

**Reference quality.** In a German comparison on 2027-01-02, VoxCPM2 read the same sentence from four Qwen VoiceDesign references and three VoxCPM2 references. The listener preferred the VoiceDesign sources for sound quality after reporting a metallic, reverberant quality across variants of the other voices. The speakers and their design instructions also differed. Use VoiceDesign alone for new references and keep VoxCPM2 available for dialogue. The design experiments below are historical.

**Age on new lines.** In a separate blind trial on the same day, a listening model estimated two Qwen VoiceDesign speakers at 57. On two new German lines per speaker, its estimates ranged from 33 to 41 with Qwen Base and 26 to 43 with VoxCPM2 using the transcript. Neither speaker consistently sounded as old as the reference with acting directions either. These results describe two speakers.

In a small trial with [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) (Apache-2.0, about 5 GB, read 2027-01-01), a listening model judged two designs for each of ten roles without seeing their descriptions. One design per role spoke new lines in German and English using the recorded design as its reference.

**Age.** The two German men requested at 82 sounded 53 and 36. The two grandmothers requested at 78 sounded 57 and 42. A rough, dry voice requested at 50 sounded 65 in one take. The oldest voice heard on the new lines sounded 55.

**Low voices.** A dark female voice stayed low on new lines in German and English (median pitch 139 and 158 Hz), though it sounded smoother and less distinctive in both. A rough female voice went from 159 Hz to 252 in German and 166 in English. When the same reference also served as a continuation prompt with its transcript, the readings were 158 and 161 Hz. The smoky quality returned in German and speaker match rose from 6 to 9 out of 10, but the pauses grew long and the English had a stronger German accent. This is worth a comparison when the voice changes register.

**Children.** Both children still sounded young in both languages. The intended boy sounded like a girl. Heard side by side, the two children sounded almost like the same person in German (9 out of 10 for similarity) and more distinct in English (4). A cast that works in one language can be hard to follow in another.

**Accents.** Indian English came through in both designs and stayed in the new English line. Both Scottish requests sounded Irish, then the selected voice sounded American on new words. The Bavarian colouring faded after the opening phrase and disappeared in the new line.

### Playing a mood

One synthetic speaker and six German lines were heard blind in the same comparison. The listener scored intensity and similarity to the original speaker separately, each out of ten.

| How the line was made | Mean intensity | Mean speaker match |
|---|---:|---:|
| Qwen Base, original reference and expressive text | 4.5 | 9.7 |
| Qwen Base, acted cue and the character's speaker embedding | 5.0 | 8.5 |
| VoxCPM2, original reference and a style instruction | 8.5 | 8.0 |

Anger worked especially well with the style instruction, scoring 9 on both measures. Panic scored 10 and 8. A breathy whisper came through clearly, though speaker match fell to 7. A strong score can mean the wrong feeling. The sad line sounded indignant and the relaxed line sounded forceful. For this speaker the plain Qwen reading was closer to both.

### Everyday dialogue

In a German comparison on 2027-01-02, four synthetic voices each spoke a statement and a question with both models. Transcription matched all 16 readings and a speaker encoder matched each to the right reference among four. A human listener still heard one VoxCPM2 question as a statement and found the emphasis odd on another voice. The listener preferred Qwen for those two voices, leaned slightly toward Qwen on a third and clearly preferred VoxCPM2 on the fourth.

Try Qwen first for conversational phrasing, questions and narration, and VoxCPM2 for anger, panic or a whisper. The preference can change with the speaker. A question can sound genuine without a rising final pitch. Listen for whether the other character would know to answer.
