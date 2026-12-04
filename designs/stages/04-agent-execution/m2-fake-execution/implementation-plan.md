# S04.M2 implementation plan — discussion draft

1. Review the [merged M1 baseline](README.md#start-here) and [M2 design](design.md) against the stage specification, decision board and milestone plan. Carry forward D79 and resolve the remaining script content in Q36 and construction/lifetime in Q30 and identify which Q17 observations the deterministic tests can provide.
2. Pin the approved harness signature, construction seam, fake message/script shape, mapper ownership and cleanup behavior in the design. Map each decision to a [test case](test-cases.md) with concrete inputs and expected observations.
3. After Sharon approves the detailed package at an exact commit, implement the harness and fake in their approved locations, with maintained tests under `app/tests/execution/`. Configure the successful fake script with the selected count and route every simulated call/result through the concrete mapper. Implement M2-T06 for counts 2 and 5, repeated names, ID pairing and repeatability. Exercise mapping, ordered delivery and normal return first, then failure, cleanup, cancellation and invocation isolation.
4. Use the [Codex handover rules](../../../governance/codex-handover-rules.md) for a separate implementation PR targeting main. Record the focused checks, full application gate, Atlas, installed-wheel verification and independent review evidence against the actual candidate.

No M2 implementation handoff or runtime change has been approved.
