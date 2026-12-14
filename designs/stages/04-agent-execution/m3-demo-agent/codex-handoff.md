# S04.M3 Codex implementation handoff

Sharon approved the [design, test cases and implementation plan](https://github.com/SharonLanger/agent-playbook/tree/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent). Copy this block into the implementation session.

```text
You are the implementation orchestrator for Agent Playbook S04.M3, Standalone DemoAgent, in https://github.com/SharonLanger/agent-playbook. Implement the approved milestone, run its checks, and return it to the design session for final review.

AUTHORITY AND BASE
Sharon approved the design, all test cases and the plan at d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698 on December 14, 2026 (“Okay, I approve this.”). The complete instruction and scope are recorded at https://github.com/SharonLanger/agent-playbook/blob/d18e27fc9b9984456c5b96e7c5bf8b3893b81001/designs/stages/04-agent-execution/m3-demo-agent/README.md#approval-record. The three guarded files are already registered on #77. The later approval-record/handoff commits do not replace the contract SHA; do not repeat the register edit on the implementation PR.
Verified main is 4a199732bca8760d04185aa80866bccf620c8f69, including M1 and M2. Refresh origin/main and check intervening changes before branching. From the compatible main tip, use branch stage-04-m3-demo-agent and open or reuse one draft PR to main titled “[Stage 04 · M3] Standalone DemoAgent”. The design branch is for reading the contract. Keep M3 design #77 (https://github.com/SharonLanger/agent-playbook/pull/77) and Stage 04 umbrella #45 (https://github.com/SharonLanger/agent-playbook/pull/45) draft and open. Return the implementation PR open for final review.

PINNED READING
Follow the live repository instructions on the implementation base (root AGENTS.md, designs/AGENTS.md and their required governance/architecture/placement references). The checked main governance files are:
- designs/governance/codex-handover-rules.md — https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/designs/governance/codex-handover-rules.md
- designs/governance/stage-milestone-workflow.md — https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/designs/governance/stage-milestone-workflow.md
Read these files at the approved SHA, even though the design branch is separate from main:
- designs/stages/04-agent-execution/m3-demo-agent/design.md — https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent/design.md
- designs/stages/04-agent-execution/m3-demo-agent/test-cases.md — https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent/test-cases.md
- designs/stages/04-agent-execution/m3-demo-agent/implementation-plan.md — https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent/implementation-plan.md
- designs/stages/04-agent-execution/m3-demo-agent/decisions.md — https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m3-demo-agent/decisions.md
- designs/stages/04-agent-execution/decisions.md — https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/decisions.md
- designs/stages/04-agent-execution/specifications.md — https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/specifications.md
- designs/stages/04-agent-execution/milestone-plan.md — https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/milestone-plan.md
- designs/stages/04-agent-execution/m2-fake-execution/README.md — https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/m2-fake-execution/README.md
- designs/stages/04-agent-execution/research/README.md — https://github.com/SharonLanger/agent-playbook/blob/d6c37c94a9e73ba08e0e269e9a54cfb2e0ac6698/designs/stages/04-agent-execution/research/README.md
On main inspect app/src/agent_playbook/agents/agent.py, execution/harness.py, execution/adapters/fake.py, execution/adapters/fake_mapper.py (execution/ is under app/src/agent_playbook/) and the existing app/tests/execution/ tests.

IMPLEMENTATION
Build DemoAgent as an ordinary Agent using the injected harness. Its async run(request) forwards the supplied ExecutionRequest with its bound handle_event and returns the same ExecutionResult. Its handler consumes the shared events. The default constructor is quiet; the module command passes stdout for live, flushed output. The command assembles the scripted fake and two virtual reads. Only FakeAdapter owns simulated latency: delay_seconds defaults to zero and a positive value waits once after delivering each tool call, before its result. Use the exact paths and semantics in the approved plan. Update app/docs/cli.md. Preserve M1/M2 contracts, error/cleanup semantics, and the ordinary harness and mapper. CrewAI, native providers and telemetry are outside M3. Leave app/examples/ alone.

TEST ROUTING
The coder implements all assertions and subcases in test-cases.md. The test-gap reviewer independently maps each one to a pytest node, meaningful assertion, result and tested SHA; a single passing function name per row is insufficient when the row has multiple cases.
- M3-T01, role tests: both read pairs and finish in order, live vs quiet output, returned result identity.
- M3-T02, role and CLI: first read completes, disconnect raises ConnectionError, no second read/finish, failure reported and exit 1.
- M3-T03, role integration: reuse the role with a changed per-call policy; denying the second read produces a normal finish and a FAILED result with the adapter’s reason.
- M3-T04, adapter substitution: change only the adapter; preserve request/result identity and render its distinct text and non-file tool call with missing ID/path.
- M3-T05, CLI and fake timing: omitted and explicit zero make no waits; --delay 15 requests two correctly placed waits; combining it with --disconnect requests one. Compare output/order, outcomes and exit codes. Substitute the sleep in automated tests.
- M3-T06, fake and CLI validation: cover fractional, negative, NaN/infinite, wrong-type and invalid CLI input. Cancel at a synchronized wait; verify propagation, existing cleanup and absence of a tool result or normal finish. Keep automated checks free of wall-clock thresholds.

VERIFICATION
Use the pinned Python 3.13.5 and uv 0.13.6 environment as in https://github.com/SharonLanger/agent-playbook/blob/4a199732bca8760d04185aa80866bccf620c8f69/.github/workflows/pr-quality.yml. Run the new role/CLI and existing M2 execution tests, the normal agent-playbook check, the Atlas freshness check, and the CI release/installed-wheel checks with fresh output. From outside the source checkout, use the installed wheel's interpreter to verify that the packaged demo module runs. Record commands, outputs, exit codes, tested SHAs, any failed attempts and the actual hosted check status.
Manually run all three commands from the repository root:
  uv run --project app python -m agent_playbook.agents.demo
  uv run --project app python -m agent_playbook.agents.demo --delay 15
  uv run --project app python -m agent_playbook.agents.demo --disconnect
Observe live progress during the approximately 30-second run and the reported failure in the last command. Record manual evidence separately from automated tests. Report any unrun check explicitly.

REVIEW AND RETURN
Use the prior Codex configuration: GPT-6.2 Sol High for orchestration, one coder and two independent read-only reviewers (design drift and test gaps). Record the actual model/effort per role; report a session-fixed orchestrator accurately. If the selected delegated model is unavailable, follow the repository replacement procedure. For an unusual technical blocker the prior workflow used GPT-6.2 Astra High as an advisor. Both reviewers must review the same frozen code/test SHA after each fix. Maximum three total rounds; if required findings remain after round three, return BLOCKED with the evidence and decision needed.
Retain status.md and the four reports for each round actually used under designs/stages/04-agent-execution/m3-demo-agent/reviews/ on the implementation branch. Track all six IDs, subcases, findings, fixes and remaining gaps. Keep the approved design/test/plan, boards and shared requirements frozen. Put newly discovered contract questions in the milestone follow-ups per the handover rules.
Return one copyable “S04.M3 — FINAL REVIEW HANDOFF” using the exact return template in codex-handover-rules.md. Include the PR, reviewed candidate vs published head and their diff, both verdicts with permanent links, test evidence, manual/wheel results and limitations. Report READY FOR FINAL REVIEW or BLOCKED. Leave merging and final acceptance to Sharon and the originating design session.
```
