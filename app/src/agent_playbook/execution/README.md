# Execution

This package owns the shared execution contracts, request, settings, result and
events. `harness.py` delivers start and finish around one invocation of an injected
adapter. Each invocation supplies its own awaited event handler.

Follow [the guarded project structure](../../../../designs/project-structure.md).
