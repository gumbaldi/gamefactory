# View, controls and scale

**Problem:** A space is cramped or empty in play, or things happen faster than the player can see and turn.

**Use when:** Before building at full size, and after a change of camera, field of view, speed or input device.

**How:** Fix the camera early. In a test room with marked distances, measure each input device:

| Measure | Sets |
|---|---|
| Narrowest width where the camera still shows the player | halls, doors, tunnels |
| Time to turn to something behind | warnings, arrival points |
| Distance seen ahead at top speed | gaps, obstacles, turns |
| Height still on screen above and below | ledges, flyers |

Distance seen divided by speed is the time to answer. Compare it with reaction plus action.

**Check in play:** Fail if a hazard shows later than it can be answered, the camera hides the player in the narrowest place, or a threat behind arrives before the slowest device can turn.

**Fails when:** Players can change the view far beyond what was measured.

**Source:** [The Level Design Book, Metrics](https://book.leveldesignbook.com/process/blockout/metrics) (camera height and field of view change felt size and speed) and [Verticality](https://book.leveldesignbook.com/process/layout/flow/verticality) (slow gamepad turning; CC BY-NC-SA 4.0), both read 2026-12-23. Table: own reasoning, untested.
