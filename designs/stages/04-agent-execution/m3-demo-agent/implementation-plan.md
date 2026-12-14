# M3 draft implementation plan

The baseline is the [accepted M2 merge](https://github.com/SharonLanger/agent-playbook/commit/4a199732bca8760d04185aa80866bccf620c8f69). The documentation base is the [Stage 04 branch head](https://github.com/SharonLanger/agent-playbook/commit/e6a2692513ec44d560c61373c96ba0f6676641da).

1. Use the Q33 entry `DemoAgent.run(request: ExecutionRequest) -> ExecutionResult` as an async method on the concrete role. Pass the supplied request and bound `handle_event` to the injected harness and return the result directly. The local entry point owns the demo request and scripted adapter. M3-T01–T04 cover normal completion, propagated exceptions, per-call settings and adapter substitution.
2. Resolve Q34 and Q36. Specify the role's event behavior, invocation isolation and local display/pacing. Align the progress assertions in M3-T01–T05 with those decisions. Keep the class and any justified helpers in the approved `agents/demo/` boundary.
3. Review the design, test cases and plan together with both decision boards and the relevant project principles. Present any guarded amendments separately before editing. Give Sharon the exact candidate SHA to approve.
4. After approval, implement the standalone role, local module entry point, maintained tests and local usage instructions in a separate PR to `main`. Reuse the M1 ABC and result semantics, the M2 fake, mapper and harness. Exercise the real local command for success and disconnect, then run the repository checks. Use the [handover rules](../../../governance/codex-handover-rules.md) for the frozen implementation and independent review.

The [M3 board](decisions.md) tracks open choices. Implementation and acceptance each require their own handoff.
