---
name: agent-drift
external: github:paul-gross/winter#601
depends-on:
  - epic:agent-ready-operation/agent-model-resolution
  - epic:agent-ready-operation/extension-declarations
  - agent-copy-render
  - skill-drift
---

# Agent drift inspection

Builds `agent_drift`, the read-only comparison of each known agent's expected copy with each harness's agent directory,
which `winter doctor` reports. Builds [drift.md](../spec/drift.md), Domain (`AgentDrift`, `AgentIssue`, and
`DriftError::AgentNotUtf8`) and Agent copies, over the `known_agents` walk of
[canonical-agent.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/canonical-agent.md) and
`resolve` and `native` of
[resolution.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/resolution.md) and
[native-fields.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/native-fields.md). Delivers
the agent bullets of `product:projection-drift`, the resolution-error bullet included; an agent source that is not UTF-8
follows `decision:agent-ready-operation/harness-projection/crash-reports`.

## Change

- `harness/drift.rs` gains `AgentDrift`, `AgentIssue` with the texts drift.md gives each, `DriftError::AgentNotUtf8`,
  and `agent_drift(files, workspace, set, known)`, empty under `none`.
- Per harness: expected from `known` in walk order, each agent resolved and rendered, a `ResolutionError` or
  `CodexValue` a failure named `<prefix>-<name><suffix>` and never an issue, its `PermissionLoss` dropped, otherwise
  `OnDisk::status` under the expected file name, a later agent of one name replacing the earlier; prefixes from every
  adopted extension whose manifest loads; actual the files, links followed, whose dashed name starts with a known
  prefix; then `Orphaned`, `Unreadable`, and `Stale` per actual name, sorted, skipping failures, and `Missing` per
  expected name not present.
- Failures are sorted by file name, then message.
- It reads through `ReadFiles` alone; `lib.rs` re-exports the new types and `agent_drift`; nothing in the binary calls
  it yet.

## Acceptance

- Component tests over fixture workspaces with an extension `kit` holding agents, whose agent directories hold copies
  written with `serialize`:
  - As written, each harness's `AgentDrift` has no issue and its `expected` count.
  - A changed tier mapping makes each copy `Stale`; an edited copy `Stale`; a removed one `Missing`; an unreadable one
    `Unreadable`.
  - A copy `kit-old.md` with no source is `Orphaned`.
  - An agent whose source stops parsing is left out of `known` by the walk, and its copies are `Orphaned`.
  - An agent whose tier has no Codex mapping gives a Codex failure naming the cause and no issue for its Codex copy,
    while its Claude copy is still compared.
  - With no adopted extension whose manifest loads, no copy is collected.
  - An agent source that is not UTF-8, walked with an `on_unreadable` that keeps `SourceError::NotUtf8` as
    `DriftError::AgentNotUtf8`, gives that error naming the extension and the file, and its copies are `Orphaned`.
- A component test: `agent_drift` leaves every file's bytes and modification time unchanged.
- `cargo dev gate slice` exits 0.

## Out of scope

- The walk and its callbacks, which the caller runs: `epic:agent-ready-operation/workspace-diagnostics`, with the
  agent-name uniqueness and override-target checks.
- The probe rows: `epic:agent-ready-operation/workspace-diagnostics`, linking to drift.md, Probe rows.
