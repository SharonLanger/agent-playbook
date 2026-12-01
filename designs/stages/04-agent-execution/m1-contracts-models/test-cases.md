# S04.M1 acceptance cases — draft

These are test-design scenarios for the contracts. Final IDs, expected values and test levels must agree with the approved [design](design.md) and [implementation plan](implementation-plan.md) before handoff.

| Case | Requirement or decision | Observable acceptance |
|---|---|---|
| M1-T01 | D24–D26 | An ordinary incomplete subclass for each of the three ABCs cannot be instantiated; a fully implemented subclass can. |
| M1-T02 | D25/D26 | Static checking rejects incompatible `run`, `map` and callback overrides; an explicit no-op `handle_event` is valid. |
| M1-T03 | D34/D36/D37 | All five accepted event classes can be constructed with their agreed fields and inspected by a concrete handler using the union. A finished event carries the same result object provided to it. |
| M1-T04 | D36–D38 | Missing provider call ID remains absent, unknown tool outcome remains distinct, and no test implies inferred call/result pairing. |
| M1-T05 | D36/D37/D54/D55; Q01/Q02/Q08 | Unit: construction accepts agreed valid values and rejects wrong types/shape immediately, without a harness. Include text=42 versus valid text, list input versus JSON object/None, and valid nullable/unknown evidence. Assert TypeError for wrong types and ValueError for agreed invalid values of the correct type, with no silent coercion. Use M1-T12–T15 for subsequent decisions. |
| M1-T06 | Q04/Q26 | Basic settings/permission data represents the approved subset and unsupported requests have an explicit contract-level outcome. See M1-T13 for scoped permission representation and later native evidence. |
| M1-T07 | C01/Q12 | Static dependency checks or import exercise show the shared contracts have no native provider, CrewAI or Langfuse imports. |
| M1-T08 | D54/D55 | Unit: a direct caller attempts invalid model construction; its exception reaches the caller and the success-only continuation is not executed. No replacement object/result is returned. Assert TypeError/ValueError according to D55 and a message identifying model, field and violated rule; do not require exact wording before formatting is agreed. No adapter/harness fixture is needed. |
| M1-T09 | D36/D54/D55 | Unit: reject with TypeError a non-JSON object nested inside otherwise valid tool input/output during construction; accept a corresponding valid nested JSON value, preserving null/unknown meanings. Do not test only the outer container. D56 snapshot preservation is covered separately by M1-T10/T11; D61 sets the readonly mapping/tuple behavior. |
| M1-T10 | D37/D54/D56 | Unit: construct tool events from valid nested objects/arrays, retain producer references, then modify top-level and nested original containers. The event retains the original values/order/nulls; no producer alias can modify its snapshot. Cover both tool input and output. |
| M1-T11 | D37/D56 | Unit: attempts to add, replace or delete nested event object entries or array elements through supported operations are rejected and the event remains unchanged. Verify outer fields and carried result stay frozen. Assert the chosen representation's mutation errors once designed; no custom hook/provider is needed. |
| M1-T12 | D54/D55/D58/D59 | Construct a request with task only. Verify medium/medium and the four default groups. Reject a blank task. Preserve leading/trailing whitespace on a nonblank task. A different effort leaves the selected tier independent. |
| M1-T13 | D16–D18/D60 | Distinguish default tools from zero tools and empty approval/denial lists. Once scoped fields are selected, represent recursive docs read and drafts-only edit independently of cwd/approval. M1 tests data. M2 tests a deterministic unsupported request. Stage 05 verifies native enforcement through permitted and denied operations. |
| M1-T14 | D58/D61 | Mutating source data or an exported JSON copy cannot change the event or reused settings. Round-trip ordered arrays, nested objects, null and scalars. Reject cycles, non-string keys, non-finite numbers and non-JSON values. |
| M1-T15 | D36/D42/D61/D62 | Reject a completed result with an error, accept an optional final text and preserve evidence on incomplete outcomes. A missing tool ID stays absent, and local IDs need no global registry. M2 exercises primary traceback, visible secondary cleanup notes, sequential awaiting and cancellation propagation. |

M1-T05/T08/T09 specify approved validation behavior. D55 fixes exception classes and required message content; the exact field matrix and remaining diagnostic assertions must be completed before design lock; this update is not implementation/test execution evidence.

No fake native stream or executed tool is required to satisfy M1. M2 will verify callback order, real mapping, cleanup behavior and successful/failed runs. Native permission effectiveness and provider parity belong to Stage 05. Evidence for this milestone will record exact command, revision, meaningful assertions and limits.
