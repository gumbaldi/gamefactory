# Studio collaboration

The Game Director gives everyone the same short team roster. For each agent, include a reachable address, assignment, interfaces, permitted write locations, recipient, and any limits on delegated decision authority. Give each Art agent a separate address. Use only internal agent channels for the current task.

## What can agents handle directly?

| Message | What to do before accepting |
|---|---|
| Question, advice, status, warning, or existing result | Exchange directly. Advice does not authorize a change. If answering requires new work, submit a request for that work. |
| Contribution already agreed upon | Accept directly if the existing assignment covers the recipient, deliverable, effort, interface, and write access. |
| Additional specialist work within explicitly delegated limits | The designated specialist must first assess and approve the specific proposal. |
| New dependency, another agent's write area, change to the game goal, format, budget, priority, deadline, or target value, or a cross-disciplinary conflict | The Game Director decides before acceptance and updates affected assignments where needed. Also escalate unclear ownership to the Game Director. |
| Work beyond the user's request or requiring external approval | Notify the Game Director, who maintains the scope and obtains any necessary user decision. |

Specialist approval applies only to the named agent, work, and limits. For example, Art A may approve an extra material sample by Art B within the agreed variants. UI/UX can assess an extra focus check, Audio an alternate mix, and Testing and Analysis an extra measurement within the agreed test window. Game Design, Story, and Programming can also receive limited approval authority. A role alone confers no authority. Neither the requester nor the person performing work that requires approval may approve it themselves. If no independent specialist has authority, the Game Director decides. The Game Director's original assignment remains valid within its stated scope.

## Messages and decisions

- Send questions and deliveries directly to the responsible active agents, using the message function of your environment and the full agent address. For inactive recipients, arrange a permitted follow-up task through the Game Director. If no direct channel exists, the Game Director relays the message and identifies the original sender. When working alone, record outstanding dependencies without inventing conversations.
- For new work, send the same brief **request** to the recipient and the responsible reviewer. Include ID and revision, purpose, input, expected result, effort, affected files or interfaces, and acceptance criteria. For example, “A3 v1 · Audio to UI/UX · Subtitles need two lines. Please check one additional view at 720p in the test layout only. Both lines and the action must remain visible.”
- **Before acceptance**, the recipient independently checks the assignment and approval authority. If approval is required, acknowledge receipt only. Do not commit to, perform, or reassign work in anticipation of approval. The reviewer evaluates benefit, risks, expertise, effort, and conflicts, then sends a decision with the ID and revision directly to both parties. The reviewer may approve, decline, or request changes. Silence and secondhand claims never count as approval.
- Submit a new revision if the scope, input version, or conditions change. After approval, recheck capacity and write access, then explicitly accept or return the request with a reason. Process duplicate messages with the same ID and revision only once. If approval is withdrawn, pause affected work, preserve existing results, and notify the Game Director.
- **Deliver** the ID, revision, location or result, checks performed, and remaining limitations. The recipient checks the agreed interface and confirms acceptance or names a specific defect. Permission to start work does not constitute acceptance of its result.
- The Game Director tracks requests that affect decisions and any blockers. For each open request, keep the ID, owner, decision, and next step in the current context. Skip log files for routine questions. If progress stalls or agents wait on each other, the Game Director sets priorities, breaks the dependency with an agreed sample, or reassigns work. Continue unrelated work in the meantime. Identify unresolved issues before closing.

## Choose model and effort

The worker runs on the cheapest model that does the task reliably. The Game Director runs on a stronger one, plans, and checks results briefly: pictures, differences and evidence, not the whole course of work. Choose the model and its effort (how long it thinks) together. Names belong into the game's `.gamefactory/settings.md`, per agent program. Without an entry choose by this table from what is available. It is a starting point, not a measurement.

| Task | Model | Effort |
|---|---|---|
| Fetch, search, rename, pass a finished prompt to an image tool | cheapest | low |
| Clear assignment: prop, text, small script | cheap | medium |
| Demanding assignment: vehicle, character, network code | cheap | high |
| Brief check of finished pictures or results | stronger | low to medium |
| Concept, security, stubborn fault | stronger | high |

- After a failed result, improve the assignment first. If it was right, go up one step: more effort, then the stronger model, and only for the part that failed. Long thinking costs tokens too.
- The highest levels need a reason.
- Check more thoroughly where a mistake is expensive: security, saves, shared interfaces.
- If effort or model cannot be set, use the default and say so.
