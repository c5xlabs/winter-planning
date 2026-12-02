---
name: reference-scenarios
external: github:paul-gross/winter#603
depends-on:
  - epic:agent-ready-operation/extension-management
  - workspace-skills
  - agent-pass
  - agents-copy-state
---

# Recorded scenarios of projection in `ws init` and copy state in `winter agents`

Records bare `ws init` over workspaces with workspace skills and extensions that ship skills and agents, and
`winter agents` over their copies, against the reference tool, and replays them against the binary, proving
[init-steps.md](../spec/init-steps.md), [skills.md](../spec/skills.md), [agents.md](../spec/agents.md), and
[drift.md](../spec/drift.md), Copy state in `winter agents`, end to end under `decision:functional-parity`. The on-disk
result of every run is the reference's; the events differ under `decision:agent-ready-operation/reconciliation-report`,
and each other registered deviation carries its `[deviation]` decision and expected result. The reference writes an
adopted extension's exclude lines and context file in the same run, so these scenarios wait for
`epic:agent-ready-operation/extension-management`, which builds them.

## Change

- Scenarios under `scenarios/ws-init/` and `scenarios/agents/`, recorded with `cargo dev record` from the reference
  tool, each over a fixture workspace whose standalones clone fixture remotes holding a `winter-ext.toml`, skills, and
  agents; event order across repositories is compared with `fan_out`.
- Each `ws-init` scenario whose `--json` events hold a `skill_*` or `agent_*` event, or where the reference prints an
  `extension_installed` event, carries `[deviation] decision = "decision:agent-ready-operation/reconciliation-report"`
  and its `expected/`, with the reference's `after/` state unchanged.
- No fixture declares a hook or an agent model override, so the reference runs no hook and writes no override warning; a
  recording that still shows one is cut down until it does not.
- No production code changes.

## Acceptance

- `ws-init` scenarios, each run twice in a row: a first projection of two skills and one agent from a standalone; the
  same under `adopt_extensions = "all"` with a manifest-less standalone; a project extension; workspace skills alone,
  under `none`; a changed skill asset and a changed tier mapping; a removed skill and a removed agent;
  `extension =
  false` on a projected extension; an opted-out extension whose prefix a live one overlaps; a removed
  entry; a changed prefix; `adopt_extensions = "none"` over earlier copies; a real directory at a skill link's
  destination; a skill whose frontmatter sets `name` under `winter` and under `all`; a skill directory named for the
  prefix; a skill whose `SKILL.md` has CRLF line ends; an agent that fails to parse; an agent source that is not UTF-8;
  an agent whose tier has no mapping for one harness; an agent with `tools` and no Codex `sandbox_mode`; a legacy link
  to a canonical agent at a copy's path.
- Deviation scenarios, each with its decision and `expected/`: an agent named `a/b` under
  `decision:agent-ready-operation/agent-names`; a workspace `SKILL.md` that is not UTF-8 under
  `decision:agent-ready-operation/harness-projection/crash-reports`; an opted-out repository whose manifest's `hooks` is
  not a table under `decision:reference-crashes`.
- `agents` scenarios with `--json`: copies in sync after `ws init`, one edited, and none written.
- `cargo dev gate full` exits 0.

## Out of scope

- `winter doctor`'s skill and agent probes: `epic:agent-ready-operation/workspace-diagnostics`.
- Behaviour across harness versions: `epic:rust-adoption/parity-validation`, under
  `decision:agent-ready-operation/harness-projection/harness-compatibility`.
