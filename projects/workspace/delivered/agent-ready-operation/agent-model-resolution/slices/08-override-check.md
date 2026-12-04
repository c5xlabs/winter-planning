---
name: override-check
external: github:paul-gross/winter#586
depends-on:
  - agent-walk
  - epic:agent-ready-operation/extension-declarations
code:
  - winter-workspace/crates/core/src/bootstrap.rs::Action
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
---

# `ws init` warns of model overrides that name no known agent

Adds `check_overrides` and the `AgentOverrideWarning` action, and runs the check in the standalone target of bare
`ws init`. Builds [resolution.md](../spec/resolution.md), Overrides naming no agent, and its `ws init` row of Where a
failure lands, over the set of the second resolution of
[extension-set.md](../../extension-declarations/spec/extension-set.md) in the standalone target of the delivered
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md). Delivers the
`ws init` half of the override-naming-no-agent bullet of `product:model-precedence` and the override check's half of the
repeated-name bullet of `product:canonical-agent-input`, under
`decision:agent-ready-operation/agent-model-resolution/resolution-failures` and `decision:reference-crashes`, whose
`NotUtf8` and `Uncaught` reports are registered deviations.

## Change

- `Action` gains `AgentOverrideWarning`, wire name `agent_override_warning`, rendered on stdout as
  `[<repo>] agent_override_warning <detail>`.
- `agent_models/overrides.rs` holds `check_overrides` as resolution.md gives it: with no override configured it reads
  nothing; otherwise it walks `known_agents` over the extensions of the set whose source exists, under the configured
  mode or `All` under `none`, and emits one `AgentOverrideWarning` naming each override agent not among the known names,
  sorted by code point. A file that cannot be read or parsed is skipped without a message; a `NotUtf8` file and each
  `Uncaught` are a WARNING log record naming the extension or file and the cause.
- `reconcile_loaded` calls it right after `workspace_exclude::finalize` when the standalone target runs, with the set of
  the second resolution; `reconcile_loaded` hands the step the invocation's `diagnostics` and `sink`, as the signature
  in resolution.md and extension-set.md, Domain, give them. The check never changes the target's success.
- `crates/core/topics/ws/init.md`, Order and effects, gains the warning in the standalone step.
- The `agent_models` row of `context/architecture/structure.md` gains `bootstrap`, for `InitEvent`, `Action`, and
  `InitSink`, and `diagnostics` among what the module may call.

## Acceptance

- Component tests of bare `ws init` in a fixture workspace whose standalone extension holds the agent `alpha`, with
  overrides `alpha`, `ghost`, and `Zed`: one `agent_override_warning` event with repo `agent_model_overrides`, location
  `""`, and a detail naming `Zed` then `ghost`, each quoted, joined by `,`, after the exclude finalization and before
  the target completes; the target succeeds and the command exits 0.
- A component test: with `--json` the event is one line with `type` `repo_action`, `action` `agent_override_warning`,
  and the same repo, location, and detail.
- Component tests: with no `[agent_model_overrides]` there is no event and no WARNING record, even with an agent file
  that is not UTF-8; under `adopt_extensions = "none"` the agent `alpha` still counts as known; an extension whose
  source is missing contributes no name.
- Component tests of the failures: an agent file that does not parse is skipped without a message, and an override
  naming it is warned of; a file that is not UTF-8 gives a WARNING record naming it on stderr; an extension whose
  manifest `hooks` is not a table gives a WARNING record naming it; in each the run goes on and exits 0.
- A component test: two agent files naming `alpha`, in one extension or two, satisfy the override `alpha` with no
  message about the repeat.
- A component test: with the standalone target skipped, no standalone and no qualifying project, an override naming no
  agent gives no event.
- `cargo dev gate full` exits 0, the recorded `ws-init` scenarios replaying unchanged.

## Out of scope

- Projecting agents in `ws init`, and skipping and pruning an agent whose resolution fails:
  `epic:agent-ready-operation/harness-projection`.
- `winter agents`' report of the same overrides: `agents-command`.
