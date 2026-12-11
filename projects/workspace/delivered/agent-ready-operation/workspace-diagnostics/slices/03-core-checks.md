---
name: core-checks
external: github:paul-gross/winter#709
depends-on:
  - doctor-run
  - doctor-command
  - epic:parallel-workspaces/repository-catalog
  - epic:parallel-workspaces/environment-lifecycle
---

# Core checks: git, the configuration, repositories, environments, symlinks, and the AGENTS.md shim

Adds `doctor::workspace::core` and calls it as step 1 of `run`, before the probes. Builds
[core-checks.md](../spec/core-checks.md), Core. Delivers the `core` source of the first bullet of
`product:workspace-health-inventory`; its second bullet, with no `python version` row between `git binary` and
`.winter/config.toml` under `decision:agent-ready-operation/workspace-diagnostics/python-probe`; the second bullet of
`product:diagnostic-startup-failure`; the remediation bullet of `product:diagnostic-repair-separation`; and the `core`
part of `engineering:health-result-isolation` and `engineering:builtin-diagnostic-authority`. Repository paths are the
`location` and `standalone_location` of `workspace_files`, and the known envs are `environments::present` of the
environment registry. The `registry` and `present` failures, an unlisted symlink directory, and an unreadable
`CLAUDE.md` are registered deviations of `decision:reference-crashes`; an unparsable state file is one of
`decision:parallel-workspaces/workspace-configuration/state-read-failures`.

## Change

- `core` answers its rows in the order of Core: `git binary`, `.winter/config.toml`, one `project repo: <name>` per
  project, one `standalone repo: <name>` per standalone, one declared with `extension = false` included, the `env:` rows
  or one `envs` row, `extension symlinks`, and `AGENTS.md shim`.
- `git binary` makes one `programs.run` of `Program::Git` with `--version`, cwd `<root>`, no timeout, `Stdin::Null`,
  `Group::Inherit`, no overlay, and no operation span, and reads the output as Core's table gives it.
- `.winter/config.toml` is one `pass` with message `parses`; the file is not read again.
- The repository rows test `is_dir` of the path, then `exists` of its `.git`, with Core's messages and remediations.
- The `env:` rows run `git rev-parse --abbrev-ref HEAD` in each worktree of each env `present` answers, join the
  problems with `"; "`, and carry the `winter ws init <env>` remediation on a `fail`. A `registry` that is `Err`, or a
  `present` that is `Err`, gives one `envs` `fail` and no `env:` row. `run` passes its `_registry` binding to the step
  and drops the underscore.
- `extension symlinks` reads `.claude/agents`, `.claude/skills`, and `.codex/skills`, never `.opencode`. It gives no row
  when none is a directory, a `fail` naming the orphans sorted and each directory it cannot list, or a `pass`.
- `AGENTS.md shim` gives the rows of Core's table; neither file gives no row.
- The check runs no program but these two git calls and writes nothing; a remediation is text only.

## Acceptance

- Unit tests of `core` (`workspace:unit-test`) over `MemoryFiles` and a fake program port, for `git binary`: a start
  error gives a `fail` with the error's text; exit 1 with stderr `boom` gives `fail` `boom`, and with empty stderr
  `git exited non-zero`; stdout `git version 2.19.1` gives `warn` `git 2.19 (recommend >= 2.20)`; `git version 2.47.0`
  gives `pass` `git 2.47`; `hello` gives `warn` `unrecognized version string: hello`; the call is `--version` with cwd
  `<root>`, no timeout, and null stdin.
- A unit test: the second row is `.winter/config.toml`, `pass`, `parses`, and no row is named `python version`.
- Unit tests of the repository rows: a missing directory gives `fail` `missing directory <path>` with the clone
  remediation; a directory with no `.git` gives `fail` `not a git repository (<path>)` with the stray-directory
  remediation; a standalone declared with `extension = false` has its row.
- Unit tests of the env rows: a state file that does not parse gives one `envs` `fail`
  `failed to enumerate envs: <the ConfigError>` and no `env:` row; a candidate env directory whose listing fails gives
  one `envs` `fail` with the `InternalError`.
- Unit tests of `extension symlinks`: none of the three directories gives no row; a dangling link in `.claude/skills`
  and one in `.codex/skills` give one `fail` naming both, sorted, relative to `<root>`, with the prune remediation; a
  `.claude/agents` whose listing fails adds `cannot list .claude/agents: <cause>`, joined by `"; "`; a dangling link
  under `.opencode` is not named; no orphan gives `pass` `no orphaned symlinks`.
- Unit tests of `AGENTS.md shim`: each row of Core's table; `@AGENTS.md\n` passes; a `CLAUDE.md` whose read fails gives
  `fail` `cannot read CLAUDE.md: <cause>` with no remediation; neither file gives no row.
- A unit test: across the cases above the fake program port sees only `git --version` and one `rev-parse` per worktree,
  and the writer port sees no call.
- A unit test of `run`: a failing listing of `.claude/skills` gives the `extension symlinks` `fail` under `core`, and
  the `AGENTS.md shim` row and the results of steps 4 to 6 still follow.
- Component tests (`workspace:component-test`) of `doctor --json` over fixture workspaces with real worktrees, each
  declaring two projects, `api` and another whose worktree in `alpha` stays on `alpha`, so that `environments::present`
  still finds `alpha` when `api`'s worktree is removed (core-checks.md, `env: <env>`): env `alpha` whose `api` worktree
  is on `main` gives `env: alpha` `fail` ``api on `main` (expected `alpha`)`` with remediation
  ``Run `winter ws init alpha` to reconcile worktrees.``; a detached `api` worktree gives
  ``api on `HEAD` (expected `alpha`)``; a removed worktree gives `api missing`; a consistent env gives `pass`
  `<n> worktrees consistent`; every `core` row comes before every other source's.
- A component test: no file of the fixture changes across those runs.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The `port` and `env-vars` sources, which read the same registry: `port-and-band-checks`.
