---
name: agent-pass
external: github:paul-gross/winter#600
depends-on:
  - epic:agent-ready-operation/agent-model-resolution
  - epic:agent-ready-operation/extension-declarations
  - agent-copy-writes
  - agent-copy-render
  - projection-steps
code:
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
---

# The agent pass of one extension, in `ws init`

Builds `project_agents(e, m)`, which renders every canonical agent of an extension for all three harnesses before
writing any of its copies, writes them, and prunes the rest, and adds it to `project` after the skill pass. Builds
[agents.md](../spec/agents.md), Projecting an extension's agents and Failures while projecting, the agent pass of
[init-steps.md](../spec/init-steps.md), Projecting one extension, and the agent lines of its Flows, Changing the set.
Agents are read through `agents_root`, `candidate_files`, and `read_agent` of
[canonical-agent.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/canonical-agent.md) and
rendered by `project` of
[native-fields.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/native-fields.md). Delivers
`product:projection-recovery`'s agent bullets, the native-format, mode, model, and tool-restriction bullets of
`product:agent-discovery`, the agent half of `product:projection-reconciliation`, and
`engineering:projection-failure-accounting`'s render preflight and vendor-write injection, under
`decision:agent-ready-operation/last-good-policy`, `decision:agent-ready-operation/agent-names`, and
`decision:agent-ready-operation/agent-model-resolution/permission-policy`.

## Change

- `harness/agents.rs` holds `project_agents`: the root from `agents_root`, an `agents_dir` that is not a string a
  `RepoError` and `Failed`; with a root, the tier table and the overrides of the workspace configuration, then per
  candidate file in order: a read failure or bytes that are not UTF-8 a `RepoError` naming the file and `Failed`, the
  copies already written kept and no prune run, and so is a parse failure `Unbuildable`; any other parse failure
  `AgentParseWarning`; a render failure `AgentRenderWarning`, no harness written; each `PermissionLoss` an
  `AgentRenderWarning` with an empty location, and the agent projected; then each of the three copies written with
  `write` in harness order, a failed write a `RepoError` naming the path and `Failed`, with no prune run.
- Then `prune` of each harness's agent directory under `m.prefix` with the names written this pass live, `AgentRemoved`
  each, a failure a `RepoError` and `Failed`, the later harnesses not pruned; otherwise `Done`. No root prunes every
  owned copy.
- Each warning goes with a WARNING log record; none changes the `PassOutcome` or the target's success.
- `project` writes no record: the `Emit` `reconcile_loaded` builds over `diagnostics` and `sink` for the two fan-outs
  writes, for each `AgentParseWarning` or `AgentRenderWarning` event a worker sends, its WARNING log record through the
  invocation's `Diagnostics`, naming the event's repo, location, and detail, and then hands the event to the sink, as
  init-steps.md, Log records, gives it.
- `project` runs the agent pass after the skill pass unless that returned `Abandoned`, loading the manifest again with
  the same failure handling, and returns true when both passes are `Done`.
- The `ws/init` topic's Standalones step states that each adopted extension's agents are installed into
  `.claude/agents`, `.codex/agents`, and `.opencode/agent` as `<prefix>-<name>`, and that an agent that fails to parse
  or render is skipped with a warning and its earlier copies removed.

## Acceptance

- Component tests of `ws init` over a fixture standalone `kit` whose manifest holds agents:
  - An agent `rev.md` ends as `.claude/agents/kit-rev.md`, `.codex/agents/kit-rev.toml`, and
    `.opencode/agent/kit-rev.md`, each equal to `serialize` of its `NativeAgent`, one `agent_created` event each; a
    repeat run emits no `agent_*` event.
  - A `[model_tiers]` entry remapping the agent's tier on all three harnesses rewrites the three copies, `agent_updated`
    each.
  - Removing `rev.md` removes its three copies, `agent_removed` each.
  - An agent whose frontmatter stops parsing gives one `agent_parse_warning` naming its file and one WARNING line on
    stderr, and its earlier copies are removed on all three harnesses.
  - An agent whose tier has no model for Codex gives one `agent_render_warning` naming it, writes none of its copies,
    and removes its earlier ones on all three harnesses.
  - An agent with `tools` and no Codex `sandbox_mode` gives one `agent_render_warning` naming `tools` and `codex`, and
    its three copies are written.
  - An agent named `a/b` gives `agent_parse_warning` and no file outside the agent directories is written.
  - An agent file of mode 0000 gives one `repo_error` naming it, earlier agents' copies are written, and no copy is
    pruned; the command exits 1. An agent whose frontmatter holds `created: 2024-02-30` does the same.
  - A skill pass that ends `Abandoned` leaves the agent directories unchanged.
  - `.claude/agents/kit-rev.md` a link to `rev.md` in the canonical source becomes a regular file and the canonical file
    is unchanged.
- A unit test of the delivery order: of a worker's `agent_created`, `agent_parse_warning`, and `agent_created` events,
  the warning's record is written to stderr after the first event reaches the sink and before the warning does, and no
  record goes with the other two.
- Failure-injection unit tests of `project_agents` with a `WriteFiles` double: the first write failing leaves no copy of
  that agent changed; the Codex write failing leaves the Claude copy new, the OpenCode copy as it was, a `repo_error`
  naming the Codex path, an `agent_created` or `agent_updated` event for the Claude copy, and no prune; a repeat run
  with the double removed makes all three current.
- An executable test: two `winter-workspace ws init` processes over one isolated workspace whose agent body changes
  between rounds, while the test reads the copies; every read sees one whole copy, and a third run leaves all three
  equal to `serialize`.
- Every recorded `ws-init` scenario replays unchanged.
- `cargo dev gate full` exits 0.

## Out of scope

- The tier table, resolution, and native fields: `epic:agent-ready-operation/agent-model-resolution`.
- Retracting an opted-out repository's agents, already run by `projection-steps`.
