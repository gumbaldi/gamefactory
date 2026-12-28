# Let the user choose

Decisions are easiest with the real thing in view. Show pictures, sounds, videos, texts or variants on a local page where the user clicks, comments and copies the answer into the terminal. Use it when there is something to see, hear or read, or for three or more open questions. Ask a single yes or no in the conversation.

1. **Prepare real options.** Two to four that differ in what the player gets. Check them first and leave out broken ones. Show how each looks or sounds in the game where that matters. Add “none of these” if that is a possible answer.
2. **Describe them** in a JSON file next to the media. Write everything in the user's language, one plain sentence per option on what it means for the player. Mark one as recommended if you have a reason. For a blind comparison leave out names, recommendation and origin.
3. **Check and serve.** From the skill directory run `python3 scripts/decide.py FILE --check`, then without `--check`. Open the page once yourself. Give the user the printed address. It works on this computer only.
4. **Go on working.** Collect open questions on one page and continue with everything that does not depend on them.
5. **Use the pasted answer.** It names the file, the chosen ids and the comments. A comment outranks the click. Record the decision where the project keeps decisions, end the server you started and treat unanswered questions as open.

```json
{
  "title": "Tavern sign",
  "intro": "The sign should be readable from the bridge.",
  "lang": "en",
  "questions": [
    {"id": "sign", "title": "Which sign?", "options": [
      {"id": "A", "label": "Carved wood", "text": "Fits the old town.", "media": ["sign-a.png"], "recommended": true},
      {"id": "B", "label": "Painted tin", "media": ["sign-b.png", {"file": "creak.wav", "label": "Sound in the wind"}]}]},
    {"id": "also", "kind": "many", "title": "What else gets this style?", "options": [{"id": "inn"}, {"id": "smithy"}]},
    {"id": "line", "kind": "text", "title": "What does the landlord say?", "value": "We are closed."}
  ]
}
```

- `kind` is `one`, `many` or `text`. A `text` question may start with a `value` to edit. Every question has a comment field.
- `media` takes pictures, sounds, videos, text files and `{"url": "http://…", "label": "…"}` for a playable build.
- `labels` translates the interface. The keys stand in `assets/decide/page.html`.

An answer on this page is a choice between the options shown. It does not replace [playing the build](player-feedback.md) or [independent checks](independent-check.md).
