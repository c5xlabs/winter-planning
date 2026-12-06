---
name: workspace-hook-scenarios
external: github:paul-gross/winter#618
depends-on:
  - program-capture
  - workspace-hook-phase
  - env-init-hook-phase
  - epic:agent-ready-operation/extension-management
---

# Recorded scenarios of the workspace hook

Records bare `ws init` and `ws init --all` with an `on_workspace_reconcile` hook against the reference tool and replays
them against the binary. This proves step 3a of [lifecycle-hooks.md](../spec/lifecycle-hooks.md), System, and the
workspace hook row of [invocation-contract.md](../spec/invocation-contract.md), Seams, end to end, under
`decision:functional-parity`. With an extension that has a manifest, which a hook needs, the reference's bare `ws init`
also writes the exclude lines and context file of `epic:agent-ready-operation/extension-management`, so these scenarios
wait for that epic, which the environment scenarios of `env-hook-scenarios` do not need. The fixture extension declares
no skills and no agents, so the skill and agent passes of `epic:agent-ready-operation/harness-projection` write and
report nothing in the reference's run (`modules/workspace/extension_symlink_service.py:55-110`,
`agent_install.py:65-160`), and the scenarios do not wait for that epic. Delivers `engineering:program-call-capture`'s
record bullet for the workspace hook.

## Change

- Scenarios under `scenarios/ws-init/` are recorded with `cargo dev record`. Each fixture workspace has one project and
  one standalone extension cloned from fixture remotes. The extension declares `on_workspace_reconcile` and
  `on_env_init`. Its hook scripts are untracked executable files that the scenario's `dirty/` places in the checkout,
  since a remote commit declares no file mode. Each script execs the stub `hookcall`, whose `env` lists the base five,
  `WINTER_WORKSPACE_PORT_BASE`, and the scope trio.
- No fixture declares `nested`, a provision handler, a service provider, skills, agents, or an agent model override, so
  the reference runs no step of `epic:agent-ready-operation/harness-projection` or
  `epic:agent-ready-operation/agent-model-resolution` that writes or reports; a recording that still shows one is cut
  down until it does not.
- No production code changes.

## Acceptance

- A scenario: bare `ws init` records one `on_workspace_reconcile` call. Its cwd is `<ROOT>/ws`, and its environment
  holds the extension's `WINTER_EXT_DIR` and no scope trio.
- A scenario: bare `ws init` with a step `env` of `WINTER_ENV = "outer"` records the hook call with `WINTER_ENV=outer`.
- A scenario: `ws init --all` over two environments records one `on_workspace_reconcile` call, then one `on_env_init`
  call per environment in discovery order, each with its own `WINTER_ENV` and index.
- A scenario: a failing `on_workspace_reconcile` makes bare `ws init` exit 1.
- `cargo dev gate full` exits 0.

## Out of scope

- `ws init <env>` and `ws destroy` alone: `env-hook-scenarios`.
