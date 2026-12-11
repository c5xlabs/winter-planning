---
name: agent-results
external: github:paul-gross/winter#713
depends-on:
  - doctor-run
  - epic:agent-ready-operation/agent-model-resolution
  - epic:agent-ready-operation/harness-projection
---

# Agent results: copies, tiers, repeated names, override targets, and unread sources

Adds `doctor::borrowed::agents` and calls it as step 9 of `run`, the last. Builds
[borrowed-results.md](../spec/borrowed-results.md), Agents, Agent names, and Override targets, with the Adoption gate
for agents. The walk is `known_agents` of
[canonical-agent.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/canonical-agent.md),
Walking known agents; the copy and tier rows are `agent_drift`, `AgentDrift`, and `DriftError::AgentNotUtf8` of the
harness-projection [drift spec](../../../../delivered/agent-ready-operation/harness-projection/spec/drift.md), which
`epic:agent-ready-operation/harness-projection` builds; an unknown override target is that of
[resolution.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/resolution.md). Delivers the
`agents` source of the first bullet of `product:workspace-health-inventory`, the agent half of its adoption bullet, the
agent part of `engineering:health-shared-judgement`, and the `agents` part of `engineering:health-result-isolation`. An
`AgentNotUtf8` row is a registered deviation of `decision:agent-ready-operation/harness-projection/crash-reports`, and
an `AgentsDir` row one of `decision:reference-crashes`.

## Change

- Under `adopt_extensions = "none"`, `agents` answers no row and does not call `known_agents`.
- Otherwise it calls `known_agents` once, over every member of `set.extensions`, with two callbacks pushing to one
  shared list, so kept failures keep walk order. `SourceError::NotUtf8` is kept as `DriftError::AgentNotUtf8`; any other
  unreadable cause writes one WARNING record through `diagnostics`, origin `doctor`, `only_when_switched` false, with
  Agents' text, and its file is skipped; `Uncaught::AgentsDir` is kept; `Uncaught::HooksNotTable` adds nothing.
- It then calls `agent_drift(files, workspace, set, &known)` and writes, with source `agents`: per `AgentDrift`, in the
  order returned, `agent copies: <v>` with the ``Run `winter ws init` to sync agent copies.`` remediation when it has
  issues, then one `warn` `agent tier: <v>` per failure with the tier remediation; then `agent names: uniqueness`; then
  `agent model overrides: targets`; then one `agent source: <extension>` row per kept failure, `warn` for `AgentNotUtf8`
  and `fail` for `AgentsDir`, with the error's text and no remediation.
- `agent names: uniqueness` groups `known` by name: no repeat gives `pass`
  `all canonical agent names are unique across extensions`; repeats give one `warn` listing each repeated name, by code
  point, with the distinct prefixes that claim it, and the rename remediation.
- `agent model overrides: targets` gives no row when `agent_model_overrides` is empty. Otherwise it is `pass`
  `all <n> override(s) target known agents`, or one `warn` naming each unknown agent, by code point, with the override
  remediation. It is not `agent_models::overrides::check_overrides`.
- It reads files alone and writes nothing.
- `context/standards/testing.md`, Tiers, adds `crates/core/tests/agent_drift.rs`, harness-projection's component test of
  `agent_drift`, to the component tests that call an entry a command does reach: it asserts on the typed `AgentDrift`
  values, which doctor's rows only render.

## Acceptance

- Unit tests of `agents` (`workspace:unit-test`) over `MemoryFiles` and a `Diagnostics` over a buffer: an extension
  whose agent `alpha` has a copy on each harness gives `pass` `agent copies: claude-code`, `codex`, and `opencode`, then
  `pass` `agent names: uniqueness`; with no override there is no override row.
- A unit test: an edited Codex copy gives `warn` `agent copies: codex` with the issue's text and the copies remediation;
  an agent whose tier has no OpenCode mapping gives `warn` `agent tier: opencode` with the tier remediation.
- A unit test: `alpha` in two extensions and twice in a third gives one `warn` naming `alpha` with the three prefixes in
  ascending order, and a name repeated inside one extension lists its one prefix.
- A unit test: overrides for `alpha` and for `ghost` give `warn` `unknown agent 'ghost'`; overrides for known agents
  alone give `pass` `all 1 override(s) target known agents`.
- A unit test: an agent file that is not UTF-8 gives `warn` `agent source: <extension>` after every drift and names row;
  an `agents_dir = 1` gives `fail` `agent source: <extension>`; both keep walk order; the other agents' rows are intact.
- A unit test: an agent file whose read fails with another cause writes one WARNING record naming the extension, the
  file name, and the cause, and gives no `agent source` row.
- A unit test: a manifest whose `hooks` is not a table gives no `agents` row naming its extension.
- A unit test: under `adopt_extensions = "none"`, with an agent directory whose listing fails and an `agents_dir = 1`,
  no `agents` row comes and no WARNING record is written.
- A unit test of `run`: an `agents_dir = 1` gives its `fail`, the other agent rows still come, and the summary counts
  it.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The override check of `ws init`: `epic:agent-ready-operation/agent-model-resolution`.
