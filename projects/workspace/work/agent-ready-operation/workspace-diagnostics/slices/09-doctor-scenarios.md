---
name: doctor-scenarios
external: github:paul-gross/winter#715
depends-on:
  - doctor-command
  - core-checks
  - port-and-band-checks
  - provision-check
  - skill-results
  - agent-results
---

# Recorded scenarios of `winter doctor`

Records `winter doctor` and `winter doctor --json` against the reference tool and replays them against the binary,
proving [doctor.md](../spec/doctor.md), [core-checks.md](../spec/core-checks.md), and
[borrowed-results.md](../spec/borrowed-results.md) end to end under `decision:functional-parity`. Delivers the
reference-parity half of `product:workspace-health-inventory`, `product:contributed-health-observations`,
`product:actionable-health-outcomes`, and `product:diagnostic-startup-failure`. Every run that reaches its checks
differs from the reference in two registered deviations: no `python version` result, under
`decision:agent-ready-operation/workspace-diagnostics/python-probe`, and provider results in place of the `capabilities`
probe, under `decision:running-environments/service-orchestration/doctor-provider-sources`. Each other registered
deviation of the three spec files has its own scenario, save those that Out of scope names.

## Change

- Scenarios under `scenarios/doctor/`, recorded with `cargo dev record`, each with a `doctor --json` step, stdout
  `json-lines`, and a `doctor` step, whose exit code and state are compared. Fixtures build projects, envs, and
  worktrees from fixture remotes, and the registry from `files/.winter/state.toml`; a scenario that needs projections
  runs `ws init` as an earlier step, with `text` stdout.
- Every scenario whose run reaches its checks carries a `[deviation]` whose `decision` lists those two ids and any
  further decision it relies on, and its `expected/`: the `python version` event removed, the reference's
  `slot: services` event under `capabilities` replaced by the `services` `providers` warning at the position of
  [provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
  Doctor, and the `finished` counts and the exit code those changes give.
- Every scenario whose run reaches its checks lists `"/message"` under `[compare]` `message_text`, so no event's message
  text is compared: doctor.md, JSON events, leaves its wording free, and the `git binary` message names the host's git
  version (core-checks.md, `git binary`). The message text of each row is proven by the unit tests of the slice that
  builds its check.
- No production code changes.

## Acceptance

- `doctor` scenarios (`workspace:scenario`): a healthy workspace with a cloned project, a standalone, an env whose
  worktrees are on its branch, a consistent registry, and the `AGENTS.md` shim; a worktree on another branch, a detached
  worktree, and a removed worktree, each in an env of two declared projects whose other worktree stays, so that
  `environments::present` still finds the env (core-checks.md, `env: <env>`); a project that is not cloned and a stray
  directory with no `.git`; a dangling link in `.claude/skills`; a `CLAUDE.md` that is not the shim, and one with no
  `AGENTS.md`; a stale registry entry, an unregistered env directory, indexes 0, the buffer slot, and out of range, and
  a shared index; a band naming no env; a workspace `doctor` probe printing a pass, a warn, and a fail, one that is
  missing, and one that exits non-zero; an extension probe under its prefix, and a manifest that does not parse under
  the extension's name; a `[provision]` with several faults, a valid one, and an empty one; skills and agents in sync
  after `ws init`, and an extension's skills and agents never projected; one agent name in two extensions; an override
  naming no agent; `adopt_extensions = "none"` with an extension probe and agents.
- Scenarios with no deviation: a configuration that does not parse, and a directory with no workspace above it, each
  with exit 1 and nothing on stdout.
- Deviation scenarios, each with its decisions beside the two above and its `expected/`: a `CLAUDE.md` that is not
  UTF-8, a `[provision]` entry whose `scope` is an array, and a `state.toml` that is not UTF-8, under
  `decision:reference-crashes`; a `state.toml` that does not parse, under
  `decision:parallel-workspaces/workspace-configuration/state-read-failures`; an extension manifest declaring
  `[provision]`, under `decision:workspace-provision-handlers`; a `skills_dir` that is not a string, an extension skill
  whose `SKILL.md` is not UTF-8 with its copy installed on `opencode`, the copy harness of the harness-projection
  [skills spec](../../../../delivered/agent-ready-operation/harness-projection/spec/skills.md), which `SkillNotUtf8` of
  its [drift spec](../../../../delivered/agent-ready-operation/harness-projection/spec/drift.md), One entry, reports,
  and an agent file that is not UTF-8, under `decision:agent-ready-operation/harness-projection/crash-reports`; an
  `agents_dir` that is not a string, under `decision:reference-crashes`.
- `cargo dev gate full` exits 0 (`workspace:full-gate`).

## Out of scope

- A directory that cannot be listed or a file that cannot be read: a fixture's `read_only` removes write permission
  alone, so the `cannot list` rows of `core-checks` and `port-and-band-checks`, its unreadable `CLAUDE.md`, and the
  `SkillUnreadable` row of `skill-results` are proven by their unit tests.
- An active provider: the reference has no built-in provider, and an expectation holds no stubbed calls, so its rows are
  proven by the tests of `doctor-run` and of `epic:running-environments/service-orchestration`.
