# Racing lines and passing places

**Problem:** A track is a row of unrelated corners: the field strings out, nobody passes, one error ends the race.

**Use when:** A circuit, rally stage or obstacle course driven for time or place.

**How:** List the lap's corners in order.

| Corner | Speed in and out (measured) | Lines possible | Passing chance | What an error costs |
|---|---|---|---|---|

- Judge corners as chains: one exit sets the next entry.
- To allow passing, give a fast approach two lines: a safe one and a quicker, riskier one.
- Widen where errors should be cheap, narrow where precision is the challenge.
- After a hard corner, leave road to recover before the next.

**Check in play:** Drive it with the game's handling. Miss each corner on purpose and time the loss: fail if one miss decides the race. With rivals, fail if no lap gives a real chance to pass.

**Fails when:** Handling changes after the track is built.

**Source:** [Luke McMillan, A Rational Approach to Racing Game Track Design](https://www.gamedeveloper.com/design/a-rational-approach-to-racing-game-track-design) (clipping points, width as margin for error, missed points as passing chances; 2011), read 2026-12-23. Table and test: own reasoning, untested.
