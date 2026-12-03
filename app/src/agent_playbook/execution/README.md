# Execution

This package owns the provider-independent execution contracts, typed events, requests, results, settings and permission data shipped in [Stage 04 M1](https://github.com/SharonLanger/agent-playbook/pull/73). The adapter and mapper ABCs and async callback type live in `execution/contracts/`. The role’s `Agent` ABC lives alongside execution in `agents/agent.py`. M2 owns the runnable harness and deterministic fake.

Follow [the guarded project structure](../../../../designs/project-structure.md).
