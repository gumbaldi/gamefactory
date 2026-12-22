# Network and multiplayer engineering

Start with the exact runtime. A dedicated server, a browser worker hosting the same simulation and a local game can have different scheduling, transport and disconnect behavior. Map the path from input to the authoritative decision and from that decision to each displayed result. Repeat the test for each supported path.

## Authority and message contracts

For each action identify who may request it, which process decides, how it is ordered, the state it affects, its confirmation or rejection, and when its effects can safely repeat. Distinguish room owner from simulation authority. Specify the lifecycle of the room, host departure, reconnect and version mismatch before testing. Preserve existing wire compatibility.

| Message | Semantics to verify | Smallest useful test |
|---|---|---|
| Input and held state | Sequence, simulation tick, edge versus sustained input, latest processed acknowledgment | Hold movement, press one action, drop or repeat a delivery in a local fixture. Exactly one gameplay consequence. |
| Durable action | Stable action identity, authority, atomic cost, result and retry semantics | Two clients claim the last resource simultaneously. Confirm one success, one rejection and equal final balances. |
| World state | Session generation, tick, full state or delta, baseline and replacement rules | Send a stale snapshot after a newer one. Drop a required baseline. Check bounded recovery to a complete state. |
| Transient effect | Originating event, lifetime and duplicate handling | Predict the action, confirm it, then reconnect. Check the effect is neither doubled nor replayed after expiry. |
| Large content or save | Version, complete transfer, size limits and activation point | Interrupt a transfer halfway. Confirm the previous valid content remains usable and a later clean transfer succeeds. |

Test the codec with known input/output pairs, boundary sizes, split multi-byte text, unsupported versions and truncated messages. Reject a partial decode before applying any fields. Confirm compatibility using client and server from the intended release pair.

## Prediction and reconciliation

For local input, keep a bounded sequence of still-unacknowledged commands. Start from an authoritative state for a known session and tick. Discard inputs already processed by that authority. Reapply later commands once in their original order, using the same fixed-step rules and collision state. Keep irreversible effects out of replay. A bounded history needs a defined resync path if the acknowledgment is too old.

Example. The client predicts through command 44. A snapshot confirms 42. Install its state and replay 43 and 44. A duplicate snapshot must not charge ammunition or emit another sound. Test a rejected move into a newly closed doorway. Record the correction distance and visible recovery time. Separate authoritative correction from presentation smoothing. See [Gambetta on server reconciliation](https://www.gabrielgambetta.com/client-side-prediction-server-reconciliation.html).

For remote entities, keep snapshots ordered by authoritative time. Sample between bracketing poses at a deliberate presentation delay. Track buffer starvation, extra delay, held poses and bounded extrapolation separately. Clear the buffer on respawn or room change. A larger buffer buys smoothness with older information. Compare a reversal and a stop as well as straight-line movement. See [Fiedler on snapshot interpolation](https://gafferongames.com/post/snapshot_interpolation/).

If the game already uses hit rewind, identify the clock mapping, history window, allowed targets and policy for cover. Reproduce the shot at both ends of the window from shooter and defender views. Check what each could see and whether the ruling matches the design. Introducing rewind changes fairness and requires a design decision. See [lag compensation](https://www.gabrielgambetta.com/lag-compensation.html).

## Transport and queues

- **WebSocket.** Inspect queue length and age separately from throughput. The browser [WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket) lacks automatic receive backpressure. Track decode time and outstanding work. Only coalesce replaceable complete state before enqueueing when the protocol permits. Never drop a required delta or durable action. With [Godot WebSocketPeer](https://docs.godotengine.org/en/stable/classes/class_websocketpeer.html), poll regularly, check readiness and process close states even during transitions.
- **WebRTC.** Verify signaling, ICE selection, channel readiness and an actual application round trip. Record whether the selected path is direct or relayed. A successful offer or echo leaves gameplay untested. Check [Godot platform support](https://docs.godotengine.org/en/stable/tutorials/networking/webrtc.html) on the real server build. Inspect [channel options](https://developer.mozilla.org/en-US/docs/Web/API/RTCPeerConnection/createDataChannel). An ordered fragment stream cannot simply be changed to unordered or partially reliable delivery without redesigning reassembly and loss recovery.
- **Backpressure.** Monitor [bufferedAmount](https://developer.mozilla.org/en-US/docs/Web/API/RTCDataChannel/bufferedAmount), oldest unsent work and the receiving queue. Define high and low thresholds from measurement. Resume sending on [bufferedamountlow](https://developer.mozilla.org/en-US/docs/Web/API/RTCDataChannel/bufferedamountlow_event) where applicable and verify room/session state again. A small sender queue alone cannot establish low end-to-end delay. Check that content transfer does not starve urgent messages.
- **Lifecycle.** Attach a connection generation to pending operations where appropriate. Discard callbacks from closed sessions. Test joining late, an idle tab, transport loss during an action and returning after the room has changed. Check for orphan timers, duplicated actors, lost ownership and retained queues.

## Evidence and fault matrix

Use isolated test peers or a controlled project harness. Start on loopback. Change only one variable at a time, then combine the realistic worst cases. Specify direction, units, seed and injection layer. Delaying decoded snapshots is a presentation experiment. Dropping simulated application messages does not reproduce TCP retransmission. Localhost, LAN, target network and relay are separate results.

| Probe | Record on both endpoints |
|---|---|
| Clean path, then added latency | Local input response, authority acknowledgment, peer visibility and confirmation order |
| Jitter, reordering or burst loss where applicable | Buffer starvation, delayed work, missed deadlines, correction tails and final convergence |
| Slow receiver or crowded scene | Queue age, bytes per peer, encode/decode time, tick lateness and memory trend |
| Disconnect during consumption, transfer or world switch | Final resources, active generation, old state cleanup, retry result and required user recovery |

Correlate by action ID, tick, generation and peer. Use monotonic durations within a single clock domain. Do not subtract unaligned timestamps across machines. [ICE candidate-pair RTT](https://developer.mozilla.org/en-US/docs/Web/API/RTCIceCandidatePairStats) measures transport checks in seconds. Report it separately from application echo and authoritative confirmation. Include route, [stats fields actually available](https://www.w3.org/TR/webrtc-stats/), sample counts and uncertainty. Use [the measurement guide](performance.md) for distributions.
