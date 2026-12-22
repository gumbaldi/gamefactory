# Controller navigation, accessibility and localization

Start at the normal entry point with the target input device. Pick one task with a consequence, such as changing the action used to evade a warning. Trace entry, correct use, an error, recovery and the next gameplay action. Include the first-run path to accessibility settings.

## Focus that survives change

Describe each screen by its initial focus, navigable controls, directional neighbors, forward and reverse traversal, back action and return target. Record stable action IDs independently of translated labels and row indices.

- Follow every supported direction from the initial control. Check that each required action is reachable, that focus remains visible as lists scroll, and that Back has a safe destination. Try the shortest and longest lists. A cycle can trap focus even when every control has four neighbors.
- A modal owns navigation until it closes. Keep the underlying selection and scroll position. Consume the opening input once. After a rebuild, resolve the saved ID against visible, enabled controls in the active scope. If it disappeared, pick a nearby valid action in the same group, then the section's safe exit. Scroll it into view. Announce the restored name, role and state where narration is supported.
- For Godot, configure directional neighbors and next/previous focus separately. Restore focus after the new controls enter the tree, for example with `button.grab_focus.call_deferred()`. Verify the viewport's focus owner after the update. A hidden control can lose focus. Keep gameplay input out of UI navigation. See [Godot focus behavior](https://docs.godotengine.org/en/stable/tutorials/ui/gui_navigation.html).
- Test a tap, sustained stick, diagonal, centered stick with drift and rapid reversal. Use separate engagement and release thresholds if input chatters. Tune the first repeat delay and subsequent cadence separately. A direction held through a transition should not race through the new screen. Check real hardware after synthetic events.

## Rebinding under interruption

Choose a conflict policy per input context. The same key may serve separate contexts. Within one context show the displaced action and offer a deliberate resolution. Retain a way to cancel capture and recover defaults even when editing Confirm or Back. Include keypad distinctions, axis sign, chords and alternate devices where supported.

Example policy for one controller and immediate persistence. Jump starts on South and Dodge on East. The player assigns East to Jump.

| Transition | Expected result |
|---|---|
| Open capture with South held | Wait for release or neutral. The opening press cannot bind itself. |
| Press East | Preview both sides of the swap. Cancel has initial focus. Gameplay receives no dodge. |
| Cancel or unplug before confirmation | Discard the proposal. Keep both old bindings. Offer reconnect or another supported input. |
| Confirm the swap | Validate the complete candidate map. Persist and activate one revision. On failure retain the previous map and show a recoverable error. |
| Unplug after commit, rebuild in another locale, reconnect holding Confirm | Keep both new bindings. Suppress stale held inputs until neutral. Restore focus by ID or fallback. Require a fresh press. |
| Restart and play | Jump uses East and Dodge uses South. Settings, help, prompts and actual actions agree. |

Test disconnection on **both** sides of the commit. Log the event, active device, focus owner, pending change, active revision and persisted revision. For an explicit Apply dialog distinguish draft, applied and saved values. On import validate version, unknown actions, invalid device codes and collisions on a copy before replacement. Repeat with a second profile to catch leaked assignments.

## Match the information and time to act

List every fact required to respond, including source, direction, urgency and available action. For each fact remove one channel and check whether the others still carry it. A generic flash cannot locate an incoming attack.

1. Mark the first **presented** cue, earliest accepted response and last successful response using repeatable inputs. Compare the usable interval on the same clock. Derive the boundary from the specific build and action. For example, a cue at tick 120 with last success at 168 offers 48 elapsed ticks if input is already enabled. A caption appearing at 150 leaves 18. Verify success at the boundary and failure one tick later under the same conditions.
2. Replay with sound muted, then with color cues removed and reduced motion enabled. Use a stable directional shape, meaningful caption and current binding where needed. Keep time-critical cues visible through camera movement and overlapping dialogue. Verify the warning in mono and when the player turns around.
3. Test hold alternatives, repeated presses, simultaneous inputs and cancellation. A toggle needs visible state and a reset policy on pause, death or focus loss. Verify that settings are reachable using the same capabilities they support.
4. Check text size, contrast against the busiest moving background, subtitle speaker identity, meaningful environmental sounds and pauses for reading. For narration inspect accessible names, values, order and changes, then listen with the supported reader. Keep affected-player testing open until observed.

Use Xbox Accessibility Guidelines for [multiple channels](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103), [captions](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/104), [input](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/107) and [navigation](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/112). Treat them as design and test prompts. Scope conclusions to the devices and people actually tested.

## Localize a live interface

- Supply a stable key, whole message, context, speaker, placeholders with example values, length constraints and a screenshot. Distinguish a verb from a noun such as “Save”. Let translators reorder named arguments and use the locale's plural rules. Check zero, one, two, larger counts and the target language's remaining forms. Compare required placeholder names and types with the source. Use [Godot gettext support](https://docs.godotengine.org/en/4.5/tutorials/i18n/localization_using_gettext.html) where applicable.
- First run [pseudolocalization](https://docs.godotengine.org/en/stable/tutorials/i18n/pseudolocalization.html) with accents, expansion and marked boundaries. Look for untranslated fragments, clipped endings, overlapping prompts and hard-coded widths. Then use real target fonts, shaping and translations. Test a missing key and a missing glyph separately.
- For right-to-left layouts, mirror reading flow and review directional neighbors. Preserve physical gamepad positions and world-space directions. Mix a player name, number, punctuation and a Latin key label inside a translated message. Check ordering, joined letter forms and fallback fonts. Use the renderer's directional isolation for inserted text, for example [HTML bidirectional markup](https://www.w3.org/International/articles/inline-bidi-markup/) on the web. Keep strings in logical order.
- Switch locale while a modal is open, a row is filtered out and a subtitle is playing. Rebuild text, sizing, scroll and focus in that order. Repeat at the smallest supported viewport and largest supported text scale. Confirm a longer spoken line still permits the intended response.

Deliver a trace with input, active screen, focus ID, visible acknowledgment and stored result, plus paired captures of the hardest layout. Distinguish automated state checks, actual rendering, native-language review and testing with players.
