# S04.M2 follow-ups

## F01 · Conflicting virtual file and directory roles

The approved [M2 design](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/design.md#preparing-the-fake-invocation) and [M2-T04](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/test-cases.md#acceptance-details-for-the-implementation-pr) use consistent virtual file targets and lexical path components. An M1 scope is a string. The contract supplies no virtual file-kind metadata when a single scenario names both `docs/ref` and `docs/ref/child` as file targets. Its spelling alone cannot establish the kind of a path.

At the orchestrator's request, GPT-6.2 Astra High checked the pinned contract and M1 representation. It found that lexical equality and ancestry satisfy the approved acceptance fixtures. It suggested an invocation-local normalized file-target set if later scenarios need deterministic handling of inconsistent trees. Such a set could reject calls to descendants of a known virtual file. Selecting behavior for those scenarios remains with the design owner. The coder received this conclusion. The acceptance contract, M1 declaration and native Stage 05 responsibility are preserved.
