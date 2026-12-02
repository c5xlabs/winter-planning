---
name: manifest-failure-scenarios
external: github:paul-gross/winter#621
depends-on:
  - program-capture
  - workspace-hook-phase
  - epic:agent-ready-operation/extension-management
  - epic:agent-ready-operation/harness-projection
---

# Recorded scenarios of a manifest that fails to load

Records bare `ws init` over an extension whose manifest fails to load against the reference tool and replays them
against the binary, proving end to end that every step loading that manifest reports it and the run exits 1, under
`decision:functional-parity`. The steps are the hook dispatch of [lifecycle-hooks.md](../spec/lifecycle-hooks.md),
Dispatch (`manifest::load(e) Err`), the skill and agent passes of `epic:agent-ready-operation/harness-projection`, and
the exclude lines and context file of `epic:agent-ready-operation/extension-management`, each loading the manifest of
`epic:agent-ready-operation/extension-declarations` on its own. The reference reports the failure from every one of
them, so these scenarios wait for both epics; they are kept apart from `workspace-hook-scenarios`, which waits for
extension-management alone.

## Change

- Scenarios under `scenarios/ws-init/` recorded with `cargo dev record`, each with one standalone extension cloned from
  a fixture remote whose `winter-ext.toml` fails to load, and no skills, agents, or agent model override.
- No production code changes.

## Acceptance

- A scenario: a `winter-ext.toml` that is not TOML gives a `repo_error` naming the extension from the skill pass, the
  agent pass, the exclude lines, the context file, and the hook dispatch; the extension's exclude block holds its path
  line alone; no hook runs; the command exits 1.
- A scenario: a `winter-ext.toml` whose `[excludes]` is malformed gives the same, with exit 1.
- `cargo dev gate full` exits 0.

## Out of scope

- The same failures through each step's component tests: `hook-dispatch` here, and the slices of
  `epic:agent-ready-operation/harness-projection` and `epic:agent-ready-operation/extension-management` that own the
  other steps.
