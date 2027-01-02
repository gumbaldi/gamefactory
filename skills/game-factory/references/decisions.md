# Let the user choose

The Director [decides the details](player-feedback.md#what-reaches-the-user). When several remarks point to one choice, recommend a direction and explain the trade-off in play. For example, show how a quieter interface makes danger easier to spot. Choose the size, color and timing of individual notices yourself unless the user asked to decide them.

For a choice that belongs to the user, show the real thing on a local page where they click, comment and copy the answer into the terminal. Ask a simple yes or no in the conversation.

1. **Prepare real options.** Two to four that differ in what the player gets. Check them first and leave out broken ones. Show how each looks or sounds in the game where that matters. Add “none of these” if that is a possible answer.
2. **Describe them** in a JSON file next to the media. Write everything in the user's language, one plain sentence per option on what it means for the player. Mark one as recommended if you have a reason. For a blind comparison leave out names, recommendation and origin.
3. **Check and serve.** From the skill directory run `python3 scripts/decide.py FILE --check`, then without `--check`. Open the page once yourself. Give the user the printed address. It works on this computer only.
4. **Go on working.** Collect open questions on one page and continue with everything that does not depend on them.
5. **Use the pasted answer.** It names the file, the chosen ids and the comments. A comment outranks the click. Record the decision where the project keeps decisions, end the server you started and treat unanswered questions as open.

```json
{
  "title": "Warnings in combat",
  "intro": "Watch the same fight in both versions. Which makes it easier to dodge?",
  "lang": "en",
  "questions": [
    {"id": "focus", "title": "When should rewards appear?", "options": [
      {"id": "A", "label": "After combat", "text": "Danger stands out, but you learn what you earned later.", "media": ["after.mp4"], "recommended": true},
      {"id": "B", "label": "As you earn them", "text": "You see each reward while watching for attacks.", "media": ["during.mp4"]},
      {"id": "neither", "label": "Neither works for me"}]}
  ]
}
```

- `kind` is `one`, `many` or `text`. A `text` question may start with a `value` to edit. Every question has a comment field.
- `media` takes pictures, sounds, videos, text files and `{"url": "http://…", "label": "…"}` for a playable build.
- `labels` translates the interface. The keys stand in `assets/decide/page.html`.

An answer on this page is a choice between the options shown. It does not replace [playing the build](player-feedback.md) or [independent checks](independent-check.md).
