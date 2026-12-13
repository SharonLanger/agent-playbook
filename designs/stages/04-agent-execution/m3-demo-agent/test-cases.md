# M3 proposed acceptance cases

These draft observations apply to the [worked design](design.md). Use the production harness, fake and mapper for the end-to-end cases.

| ID | Exercise | Observable assertion |
|---|---|---|
| M3-T01 · Q33/Q34 | Run the two-read demo | The handler observes start, the fake's text, two matching call/result pairs in order and normal finish. Under the proposed report option the caller gets completed status and two successful reads. |
| M3-T02 · Q33/Q34 | Select the disconnect after the first action | The first successful read is visible before the Python call raises `ConnectionError`. The second call and finish are absent. The shell command reports failure, exits 1 and prints no successful summary. |
| M3-T03 · Q33 | Deny the second virtual read through the request policy in a focused test, or use equivalent existing harness evidence plus a role-level fixture | For the report option, the caller sees failed status, the adapter's error and one successful read. The failure returned by the adapter and the exception in M3-T02 remain distinguishable. Settle the test seam with Q33. |
| M3-T04 · Q34 | Run the task twice | Each run reports its own two successful reads and has its own progress. No count carries over. Settle per-invocation ownership in the design. |
| M3-T05 · Q36 | Watch the documented command once locally, then run the same scenario with zero delay | Progress reaches the terminal during the manual run and both runs produce the same outcome. Automated assertions use ordered observations and no wall-clock threshold. |

Once Q33 is decided, retain the assertions appropriate to the selected result in this file, the design and the plan.
