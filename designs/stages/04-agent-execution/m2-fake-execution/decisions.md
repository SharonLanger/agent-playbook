# S04.M2 decisions and open questions

This board owns the harness and deterministic fake decisions D79–D89. Sharon approved the complete package at [ba43312d](https://github.com/SharonLanger/agent-playbook/commit/ba43312d2997c24e8002f6e162ad108da01a7a8a). The [milestone status](README.md#milestone-status) records implementation, acceptance and the advisory follow-up.

## D79 — configurable simulated tool-call count

2026-12-04 · Revision 54 · **Approved by Sharon in the M2 design discussion.** The person configuring the fake chooses how many tool calls its successful script simulates. With the same M1 request, a fake set to 2 produces two calls and two matching results; set to 5 it produces five of each. The fake sends provider-shaped messages through its mapper in repeatable order. Different calls may use the same tool name; each scripted call has its own ID and its result carries that ID.

Sharon wanted multiple observable actions to test the mapper. A fixed five-call script was simpler, but changing the number would require editing the fixture. He chose option two, putting the count in fake setup. A tool declaration still describes availability or permission. M1 request fields and the shared harness API carry no count. The earlier random-number example and the suggested watchable demo delay remain historical examples. [M2 design and remaining choices](design.md#configurable-simulated-calls)

## D80 — scenario selects simulated tools and order

2026-12-04 · Revision 55 · **Approved by Sharon.** The person configuring the fake chooses which simulated calls the scenario makes and in what order. D79 counts calls across the whole successful scenario. The M1 request supplies available tools and permission rules. Granting an additional tool leaves an already-permitted scenario’s actions intact.

The alternative was to cycle automatically through the available tools. That would make a read-only reviewer start editing merely because the request permitted edits. Sharon chose scenario-defined behavior and confirmed examples of five reads, five reads followed by five edits, and alternating reads and edits. These are examples for verifying the mapper. At D80 these fixture details were open. D89 specifies them for review. See the [scenario examples](design.md#scenario-defined-actions) and [acceptance case](test-cases.md#scenario-selection-acceptance).

Approval history before this move is available at the [D79 approval entry](https://github.com/SharonLanger/agent-playbook/blob/f16d4ebf3a57db46bb547b30529bb489e57a864e/designs/stages/04-agent-execution/decisions.md#d79--configurable-simulated-tool-call-count) and [D80 approval entry](https://github.com/SharonLanger/agent-playbook/blob/c6f4953c0719551d291101f93464cc509ada1b8b/designs/stages/04-agent-execution/decisions.md#d80--scenario-selects-simulated-tools-and-order).

## D81 — scenarios describe actions

2026-12-10 · **Approved by Sharon** in the M2 design discussion when he selected option B. The scenario author supplies ordered actions. The fake generates deterministic provider-shaped messages for those actions and passes them through its concrete mapper. For five simulated reads followed by five edits, the fake supplies the call IDs and their matching results. The handler receives the mapped events in order.

The alternative was to require the author to script each individual call and result message. That gives direct control over unusual evidence, but makes a ten-call scenario verbose and easy to mispair. Focused mapper tests can supply a single explicit message for such cases. For example, when a simulated tool result omits its call ID, the mapper preserves `tool_call_id=None` under M1’s D38. The [acceptance cases](test-cases.md#scenario-selection-acceptance) exercise both paths.

## D82 — default payloads and per-action overrides

2026-12-10 · **Approved by Sharon** when he accepted option 2, defaults with optional per-action overrides. Each simulated action has repeatable default tool input and result output. The scenario author can supply input, output, or both for an individual action. The fake still generates the matching call ID and sends its messages through the mapper.

With five reads, the author can set just the third read’s path and returned text. The other four reads use the same defaults as a five-read scenario with no overrides. Fixed defaults alone would keep the setup smaller, but exercising a particular value through the whole execution path would depend on the built-in examples. The chosen approach keeps short scenarios and makes that end-to-end check possible. The [acceptance case](test-cases.md#per-action-payload-acceptance) compares both runs. D89 supplies the setup syntax and fixture defaults left open at D82.

## D83 — default success and optional final result

2026-12-10 · **Approved by Sharon** when he selected option B in the M2 design discussion. On normal return, the fake supplies a completed execution result by default. The scenario author can specify the final result independently of the simulated tool outputs. Five successful reads can accompany either a completed review with final text or a failed review with an explanation. The harness awaits one finish event carrying the same result object that reaches the caller. A raised exception still follows the separate M1 exception path.

Requiring every scenario to specify a final result would make the outcome explicit in each fixture, but a scenario that only checks call count or order would also have to specify it. Default success keeps those cases short. An explicit outcome lets a test exercise the caller’s response to failure while holding the tool actions constant. See [M2-T01](test-cases.md#final-result-acceptance).

## D84 — one simulated call per ordered action

2026-12-11 · **Approved by Sharon** when he selected option A. The author supplies a finite sequence of actions in execution order. Each occurrence schedules one simulated tool call, so the sequence length gives the planned count under D79. Five reads followed by five edits schedule ten calls. Alternating a read and an edit five times also schedules ten, in a different order. If delivery stops early, the handler can observe fewer calls than planned.

A separate total and a repeating pattern would make long, repetitive scenarios short to write, but would require a rule for a pattern that ends partway through a repetition. With one sequence the author controls the exact ending, including repeated occurrences of the same action. Each occurrence gets its own call ID under D79. [M2-T06](test-cases.md#configurable-count-acceptance) checks the count and [M2-T07](test-cases.md#scenario-selection-acceptance) checks the order. At approval, the Python setup syntax and the empty-sequence case were open. [D85](#d85--an-explicitly-empty-action-sequence-is-valid) answers the latter.

## D85 — an explicitly empty action sequence is valid

2026-12-11 · **Approved by Sharon.** A scenario author may supply zero tool actions. For example, a reviewer can answer from text supplied in the request even when the request permits reads. The fake still prepares the invocation. On normal return, the handler receives start and finish with zero tool-call or tool-result events. The caller receives the same execution result carried by finish under D83.

Requiring at least one action could catch an accidentally empty tool fixture, but a reviewer answering directly would then need a different fixture. A test that expects five reads already checks its own required count. [M2-T06](test-cases.md#configurable-count-acceptance) covers both the zero-call and multiple-call paths. At the time of D85, the omitted-sequence case was open. [D87](#d87--fake-setup-requires-an-action-sequence) settles it.

## D86 — reuse a configured fake across independent runs

2026-12-11 · **Approved by Sharon** after clarifying option A using parallel reviewers with different prompts and permissions. Assembly can build a harness with a configured fake once per scenario and reuse the pair for sequential or overlapping calls. It can build another pair when a caller needs a different script. Each call starts at the first action and uses its own request, prepared permissions, callback and execution state. Each caller receives its own run’s outcome. A caller collecting events for separate reviews supplies a separate recording destination for each invocation.

Constructing a fresh pair for every call makes it easy to inspect each fixture in isolation but repeats setup. Reuse exercises D75’s same-adapter isolation with the same or different roles. This choice concerns the M2 fake. Stage 05 owns the lifetime of real provider sessions. See the [run behavior](design.md#independent-runs-on-a-shared-fake) and [M2-T05](test-cases.md#overlapping-runs-acceptance).

## D87 — fake setup requires an action sequence

2026-12-11 · **Approved by Sharon** when he chose option A. The scenario author supplies the actions when configuring the fake. Omitting them fails at setup, before any run starts. Supplying an explicitly empty sequence is a valid setup for a zero-tool run under D85. A configured fake can still serve multiple invocations under D86.

Defaulting to an empty sequence would save a few characters in a direct-answer scenario. It would also allow a fixture intended to exercise the mapper to return success after its author forgot the script. Requiring the sequence catches that mistake at setup. The [M2-T06 setup and run cases](test-cases.md#configurable-count-acceptance) verify both behaviors. D89 supplies the Python setup left open at D87.

## D88 — scenario-controlled disconnect

2026-12-11 · **Approved by Sharon** when he selected option A. The scenario author may configure the fake to disconnect after a chosen number of completed simulated tool actions. In a five-read scenario configured to disconnect after two, the fake awaits delivery of the second matching result, raises before the third call, and cleans up. The caller receives the original exception. The handler receives no finish event. Omitting the setting leaves the usual normal-return path available under D83.

Injecting the disconnect only from a test would keep fake setup smaller, but a standalone caller would need special test code to reproduce the same failure. The optional scenario setting makes this case repeatable with the ordinary fake and its mapper. D84 still counts five planned calls. D86 keeps the completed-action count local to each invocation. The stage’s exception and cleanup rules govern the outcome. See [M2-T02](test-cases.md#simulated-disconnect-acceptance) and the [design](design.md#simulated-disconnect).

## D89 — fake message mapping and local test fixtures

**Selected by the design agent under Sharon’s delegation on 2026-12-11. The package was pending review at this checkpoint.** Sharon subsequently approved it at [ba43312d](https://github.com/SharonLanger/agent-playbook/commit/ba43312d2997c24e8002f6e162ad108da01a7a8a). In an ordinary nonempty script the first assistant message carries a completed text block and a call block. The fake mapper returns the two events in order and the adapter awaits each callback. This exercises D26 and D49 even if a future adapter uses a different native message layout. Using a combined message only in a mapper unit test would miss an adapter that discarded the second event. Claude’s block-based messages and AgentDock’s mapping boundary informed this choice. The fake uses its own private types. [Stage research](../research/README.md) · [Worked example](design.md#one-read-through-the-mapper)

The other delegated choices concern local construction, repeatable defaults and test observation. The harness takes the M1 adapter and each call supplies its handler. Fake-only options belong to fake setup. Tests record handler deliveries and instrument the fake session at preparation, startup and cleanup. A shared provider-message format, persistent inspection API or general fault-injection framework would create dependencies for future providers without improving these M2 checks. [Setup](design.md#construction-and-defaults) · [Acceptance and implementation map](implementation-plan.md#requirements-to-acceptance)

## Shared decisions used by M2

| Stage decision | Consequence for the M2 harness or fake |
|---|---|
| [D42, lifecycle ownership](../decisions.md#lifecycle-ownership-and-event-dispatch--revision-20) and [D49, sequential delivery](../decisions.md#sequential-event-delivery--revision-26) | The harness delivers the lifecycle events. The fake feeds its provider-shaped messages through its mapper and awaits each mapped callback in order. |
| [D48, cleanup failure precedence](../decisions.md#cleanup-failure-precedence--revision-25) | The failure fixtures must show which exception reaches the caller when cleanup also fails. |
| [D75, adapter invocation](../decisions.md#d75--prepare-tools-inside-the-adapter-invocation) | The harness calls the fake once per invocation. The fake prepares the request before starting its simulated session. |

## Open questions

| ID and owner | M2 disposition and later owner |
|---|---|
| Q36 · M2 design | **Accepted and verified for M2.** D79–D85 and D87–D88 settle action selection, counts, payloads, normal results and disconnects. [D89](#d89--fake-message-mapping-and-local-test-fixtures) supplies exact setup, private fixture shapes, deterministic defaults and the worked end-to-end mapper case. The original random-number idea remains historical. Optional watchable delay belongs to [M3](../milestone-plan.md#s04m3--one-deterministic-application-agent). |
| Q30 · M2 portion | **Accepted and verified for M2.** D22 owns provider selection and injection, D86 covers optional reuse, and the approved design specifies constructor, per-run state, callback and fake mapper placement. Native sessions and application configuration retain their own integration decisions. |
| Q17 · M2 portion | **Accepted and verified for M2.** M2-T01–T05 prescribe distinct handler and fake-session observations for startup, failure, cleanup, cancellation and overlap. Production logging is still owned by the [stage board](../decisions.md). |
