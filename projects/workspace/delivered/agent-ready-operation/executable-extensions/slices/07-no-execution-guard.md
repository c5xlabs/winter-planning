---
name: no-execution-guard
external: github:paul-gross/winter#610
---

# Prove that reading commands run no contribution

Adds an executable test that runs every command which only reads, plus the help of every registered command, over a
workspace whose every hook, probe, and lint script leaves a marker when it runs. The test asserts that no marker
appears. Delivers `product:read-without-execution` and the inspection half of the second bullet of
`product:controlled-execution`: a broken contribution cannot block a command that never starts it. Proves the "every
other command" line of [invocation-contract.md](../spec/invocation-contract.md), Commands that start a seam, and
`engineering:external-participation`'s rule that reading a declaration runs nothing. The test guards against
regressions. It passes before any seam exists and keeps the line true as `ws init`, `ws destroy`, and later commands
gain seams.

## Change

- A fixture workspace for the test declares a standalone extension, which is a plain directory, and a project extension.
  Each holds a `winter-ext.toml` that declares `on_env_init`, `on_env_destroy`, `on_workspace_reconcile`, `doctor`, and
  two `lint` scripts. The workspace configuration declares `doctor` and `lint` too. Every script is executable and
  appends its own name to one marker file under the isolated tree. One env worktree exists.
- `crates/cli/tests/` gains the test. It starts the built binary with `ws status`, `ws status --json`, `ws list`,
  `ws worktrees`, `ws index <env>`, `ws diff`, `ws fingerprint`, `ws prune`, `repo list`, `context`, `context topics`,
  and `--help` for the root and for every command path. The paths are read from the command files under
  `crates/core/src/commands/`, the files the library's build script discovers the command tree from: each file is one
  path and each directory one group. Afterwards it asserts that the marker file does not exist.
- No production code changes.

## Acceptance

- The test passes on the tree. A control step in the same test runs one fixture script directly and sees the marker
  appear, so an absent marker cannot come from a script that never writes. The control step then removes the marker.
- On a failure, the message names the command that left the marker and the scripts the marker lists.
- Every command path is covered by the `--help` loop: a test asserts that the loop visits one path per command file and
  per group directory under `crates/core/src/commands/`, and that every subcommand the root's and each group's `--help`
  lists is among them.
- `cargo dev gate slice` exits 0.

## Out of scope

- The commands that start seams: `ws init` (`workspace-hook-phase`, `env-init-hook-phase`) and `ws destroy`
  (`env-destroy-hook-phase`). `winter doctor` and `winter lint` belong to
  `epic:agent-ready-operation/workspace-diagnostics` and `epic:agent-ready-operation/context-quality`.
- Commands that later epics add, such as `winter agents`. They join the list only once they exist.
