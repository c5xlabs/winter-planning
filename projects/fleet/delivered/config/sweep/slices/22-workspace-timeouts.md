---
name: workspace-timeouts
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/environments/factory.py::_build_basic
  - blizzard/src/blizzard/runner/environments/factory.py::_build_winter
  - blizzard/src/blizzard/runner/environments/internal/winter_cli.py::SubprocessWinterCli
  - blizzard/src/blizzard/runner/host_config.py::_workspace
external: github:paul-gross/blizzard#2778
---

# Workspace provisioning timeouts

Makes the git and `winter` call timeouts workspace settings ([inventory.md](../spec/inventory.md) §Workspace). Delivers
part of `product:constants-promoted` and `engineering:one-read-path`.

## Change

- `workspace[].git_timeout_seconds` (unset: `300` for a basic workspace, `60` for a winter one, as its account states)
  and `workspace[].winter_timeout_seconds` (default `120`), `session` `NUMBER` keys on the workspace record. Each key is
  declared in `runner/config_keys.py`, parsed in `runner/host_config.py`, carried by `HostSettingsReader._resolve`'s
  copy-forward so a record write reaches it, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md`, a row in the knob list, and a change note (`engineering:knob-account`).
- `WorkspaceSettings` carries both; `_build_basic` and `_build_winter` pass them to `SubprocessEnvGit`, and
  `SubprocessWinterCli` takes its timeout as a constructor argument. A record write rebuilds that workspace's provider.
- `CLONE_TIMEOUT` and `ENV_GIT_TIMEOUT` remain only as each provider's default for an unset key. `WORKTREE_GIT_TIMEOUT`
  stays in code.

## Acceptance

- A git or `winter` call outliving the configured timeout fails the acquire, and unset keys keep each provider's current
  timeout: `blizzard:unit-test-scoped`.
- Writing the record rebuilds only that workspace's provider: `blizzard:unit-test-scoped`.
- No code reference to `WINTER_CLI_TIMEOUT` remains, and comments and tests naming it are updated: `blizzard:typecheck`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
