# S04.M2 round 05 — design expectations recorded before candidate inspection

Independent design-drift reviewer · GPT-6.2 Sol High

Authority is the frozen [stage specification](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/specifications.md#L108-L140), [D68–D71](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/decisions.md#L68-L92), and [M2 design](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/design.md#L82-L96), combined with Sharon's explicit round 05 correction scope. No proposed code, tests or candidate diff were inspected before this record.

## Derived outcomes

Use `/repo` as the effective working directory. Give each tool its own recursive `docs/` availability. For edit and write use matching preapproval unless the case intentionally changes it. Denials are absent unless specified.

| Original action input path | Normalized target | Expected tool outcome for read, edit and write |
|---|---|---|
| `docs`, `./docs`, `/repo/docs` | `/repo/docs` | Failed for each spelling. The scope's directory spelling identifies that normalized target as a directory in this invocation. The directory grant covers descendant file operations. Availability or preapproval cannot convert the directory itself into a file. |
| `docs/`, `docs/.`, `docs/sub/..` | `/repo/docs` | Failed for each spelling. These spellings also provide direct directory evidence at the action input. Preserve the round 04 result. |
| `docs/LICENSE` | `/repo/docs/LICENSE` | Succeeded. A plain filename needs no extension. |
| `docs/sub/../guide.md` | `/repo/docs/guide.md` | Succeeded after lexical normalization inside the directory scope. Preserve the original action input in the observed call. |
| `README`, explicitly available, with preapproval for mutations | `/repo/README` | Succeeded as the named virtual file. Its lack of extension does not make it a directory. Through the `docs/` scope alone it is unavailable. |
| `docs/../outside.md` or `docs-old/guide.md` | `/repo/outside.md` or `/repo/docs-old/guide.md` | Failed through the `docs/` scope. Internal parent segments normalize first and whole components distinguish the sibling. |

A directory's kind is independent of the policy role or tool attached to the declaration. For example, a `docs/` scope in preapproval or denial makes its normalized path a known directory even when a broader available scope could otherwise match it. The evidence does not grant any tool, authorize a file operation or extend a denial to another tool. Explicit kinds are used only where the virtual fixture establishes them. Inferring a kind from a filename suffix, searching the actual workspace, adding shared M1 metadata, or deciding F01's contradictory virtual targets is outside this correction.

## Separately track availability, approval and denial

With an edit available under `docs/`, edit auto-approved under `docs/drafts/`, and edit explicitly denied under `docs/drafts/private/` in the same `/repo` invocation:

- `docs/drafts/guide.md` succeeds. It is available and preapproved.
- `docs/public/guide.md` fails for lack of preapproval. Broad availability cannot authorize mutation by itself.
- `docs/drafts/private/guide.md` fails due to matching denial despite availability and preapproval.
- `docs`, `docs/drafts` and `docs/drafts/private` fail as directory targets. Their canonical paths remain directories regardless of which policy collection supplied the evidence.
- If read and write have their own available scopes, an edit-only denial does not apply to the corresponding read or write. Write still requires its own preapproval. A preapproval outside availability cannot make the file available.

A blocked action is an observed tool failure through the concrete mapper. The handler still receives the original call and its matching failed result. A one-action scenario without an explicit result or disconnect returns a failed execution result after cleanup and sends a normal finish with that same object. The approved explicit result and disconnect behavior remain as specified. [M2 design, lines 5–9, 63–66, 82–94](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/design.md)

## Isolation and prior regressions

Directory evidence belongs to the prepared options of the invocation that supplied it. In two overlapping runs on one configured fake, a scope spelling in one run cannot decide the virtual kind in the other. A discriminating example uses the same plain `docs` action and `/repo` working directory for both. The first run declares `docs/` as a directory and fails its file action. The second run supplies `docs` as an exact virtual file with no conflicting directory fixture and succeeds. Give both runs local handlers, overlap them explicitly, and verify the independent results and finish identities. A directory in one invocation cannot affect a subsequent reused invocation, nor can another run's denial or preapproval leak into it. [D75](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/decisions.md#L42-L48) · [M2 design, lines 13–15 and 84–96](https://github.com/SharonLanger/agent-playbook/blob/ba43312d2997c24e8002f6e162ad108da01a7a8a/designs/stages/04-agent-execution/m2-fake-execution/design.md)

Earlier corrections still require rejection before normalization of raw NUL-bearing scope strings and configured working directories, failure for actions targeting the known working directory or its ancestors, and failure for action inputs spelled as directories. Preparation is lexical and begins from the invocation's captured base, keeps original declarations and category meaning intact, and requires no actual file operations.
