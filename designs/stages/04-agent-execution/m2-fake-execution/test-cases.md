# S04.M2 test cases — discussion draft

These draft IDs collect behavior already allocated to M2. Select fixtures and exact assertions during detailed design. The [M1 acceptance document](../m1-contracts-models/test-cases.md) retains the original scenarios.

| ID | Scenario | Observable evidence |
|---|---|---|
| M2-T01 | Normal return and mapping | A recording handler sees one start, ordered content/tool events from the fake mapper and one finish. A native message with no mapping adds no event. The caller and finish event receive the same result. Check [default success, explicit success and a normally returned failure](#final-result-acceptance) under D83. |
| M2-T02 | Handler or adapter raises | A start-handler failure prevents the adapter call. A midstream handler or adapter failure stops subsequent delivery. Finish is skipped after an exception and a failed finish handler is never retried. The caller observes the primary exception. Exercise the [scenario-controlled disconnect](#simulated-disconnect-acceptance) under D88. |
| M2-T03 | Sequencing, cleanup and cancellation | Hold a callback until explicitly released and observe that subsequent delivery waits. Combine a primary failure with a cleanup fault and check the primary traceback and secondary note. Check cancellation propagation. |
| M2-T04 | Tools, permissions and model preparation | With an unknown tool, unenforceable scope or unsupported explicit model choice, verify failure before fake session startup. Exercise the [M1-T13/T16/T18/T19 follow-through](../m1-contracts-models/test-cases.md), including working-directory fallback, denials, model tier/effort and scoped write binding. Preparation executes zero tools. |
| M2-T05 | Overlapping invocations | Under [D86](decisions.md#d86--reuse-a-configured-fake-across-independent-runs), [overlap two runs](#overlapping-runs-acceptance) on the same harness and adapter with different prompts, scopes and recording handlers. Inspect the options consumed at each fake session start. Each invocation receives its own scope and each explicit declaration is prepared once. |
| M2-T06 | Configurable count through the mapper (D30/[D79](decisions.md#d79--configurable-simulated-tool-call-count)) | Under [D84](decisions.md#d84--one-simulated-call-per-ordered-action), run the same request with action sequences of length zero ([D85](decisions.md#d85--an-explicitly-empty-action-sequence-is-valid)), two and five. Check the omitted-sequence setup error under [D87](decisions.md#d87--fake-setup-requires-an-action-sequence), observe the mapped pairs and repeat a configuration to check deterministic delivery. |
| M2-T07 | Scenario selection and order ([D79](decisions.md#d79--configurable-simulated-tool-call-count)/[D80](decisions.md#d80--scenario-selects-simulated-tools-and-order)) | Compare read-only, grouped and alternating scenarios. Assert the ordered tool names and ID-linked results. |
| M2-T08 | Missing relationship in one explicit mapper input (D38/[D81](decisions.md#d81--scenarios-describe-actions)) | Map a fake result message with no call ID and check the observed result keeps its output, status and absent ID. |
| M2-T09 | Per-action input and output ([D82](decisions.md#d82--default-payloads-and-per-action-overrides)) | Compare five default reads with a run that customizes the third. Check the generated messages, observed events, ID pairing and the four unaffected reads. |

### Simulated disconnect acceptance

M2-T02 uses the ordinary configured fake and concrete mapper. Set up five permitted reads and select a disconnect after the second completed action. Record events in order. Assert one start, the first two calls and their matching successful results, zero later tool calls or results, and zero finish events. Hold the second result callback before it returns and verify the invocation is still pending. Release it and capture the original disconnect exception at the caller. Verify the fake session’s cleanup has run by the time the caller catches it.

As a control, run the same five actions and request with the disconnect setting omitted. Assert all five mapped pairs, one finish, and the same result at finish and return. M2-T03 covers an additional cleanup fault while a primary exception is in flight.

### Overlapping runs acceptance

Configure one fake with two distinguishable simulated reads, first `docs/public/first.md` and then `docs/public/second.md`. Use the same harness and fake for both reviewers. Give A a design-summary prompt and read scope `docs/`. Give B a release-summary prompt and narrower read scope `docs/public/`. Both paths are permitted in both reviews. At each fake session start, capture the task and prepared scope actually consumed there. Assert that they match that invocation and that its explicit tool declaration was prepared once.

Use separate recording handlers. Hold A’s handler after it records its first tool call and before it returns. Start B and let it finish while A is held. B’s recorder must contain its own start, both reads in order with paired results, and one finish. A’s recorder must still end at its first tool call. Then release A and verify it receives the matching result, the second read and result, and one finish. Compare IDs within each run and check each finish carries the result returned to its caller. Use explicit synchronization so these checks do not depend on sleep durations.

### Final result acceptance

Use the same request and the same five successful simulated reads for three runs. Omit the final result in the first scenario and assert `completed` with no error. In the second, supply a completed result with distinctive final text and assert the caller receives that text. In the third, supply a failed result with the error `Required section missing from all five documents.` Assert the caller receives the failed result normally and sees that exact error. In every run check all five successful tool results, one finish after the mapped events, and `finish.result is returned_result`. M2-T02 separately exercises an adapter that raises.

### Configurable count acceptance

First try to configure the fake with the actions omitted. Assert that setup raises at that point, without calling the harness or supplying a handler. This catches an accidental empty default or a check delayed until the first run.

For the zero-call case, pass an explicitly empty action sequence and a valid request that permits reads. Supply a completed result with a distinctive direct answer. Assert that the handler sees one start first and one finish last, zero tool-call and tool-result events, and that the caller receives the direct answer in the same result object carried by finish. M2-T04 covers preparation failure.

For the two multiple-call cases, give the fake two ordered actions in one run and five in another. The fixture supplies only the actions. For each sequence of length N, capture the scripted messages entering the concrete fake mapper and the events delivered to the recording handler. Assert exactly N call events and N result events, N distinct call IDs and exactly one matching result for each ID. Include a repeated tool name so correlation by name alone would fail. Compare the observed order and payloads with the expected fixture, and repeat the same setup and request to verify repeatability. Separately assert the single start, the single finish and the returned result as in M2-T01. No file access or real tool call is needed to produce this evidence.

### Scenario selection acceptance

1. Run a five-read scenario with read access. Repeat after also permitting edits, keeping the scenario, task and read access the same. Both runs deliver five `read_file` calls and five matching results, with zero `edit_file` calls.
2. Keep one request permitting both tools and configure two different ten-action sequences. Expect five reads followed by five edits in the first run. Expect alternating read/edit calls in the second. Assert the exact call sequence: totals alone are identical and would miss an ordering defect.
3. Configure only the ordered actions. Capture the fake-generated messages at the mapper input and compare them with the delivered events. For each run, match all results to the scripted calls by their execution-local IDs and verify the chosen tool sequence passed through the fake mapper. All three scenarios use simulated effects.

### Missing call ID acceptance

Give the concrete fake mapper one explicit tool-result message containing a known output and status and omitting the call ID. Assert the mapped list has exactly one `ToolResultObserved`, its output and status match the fixture, and its `tool_call_id` is `None`. This tests the mapper independently of the generator, whose ordinary successful actions supply matched IDs.

### Per-action payload acceptance

Use the same request permitting reads under `docs/` for each run. Record the ordered inputs and outputs of five default reads. Repeat with the third action’s input supplying the path `docs/design.md` and its output supplying distinctive text such as `Third read: design draft`. Choose fixture defaults distinguishable from these overrides. Observe the custom values at the mapper input and in the handler’s third call and matching result. Pair the events by their generated ID within each run. Compare positions one, two, four and five with the baseline. Repeat with only the third input changed and then only the third output changed. The omitted side keeps its baseline value.

The test recorder can show local delivery and fake state. Native permission and filesystem effects require separate Stage 05 evidence.
