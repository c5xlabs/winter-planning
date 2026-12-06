---
name: space-command
external: github:paul-gross/winter#729
code:
  - winter-workspace/crates/core/src/termination.rs::CommandError
depends-on:
  - home-tail-join
  - epic:agent-ready-operation/extension-management
  - epic:parallel-workspaces/component-runtime
---

# `winter space KIND` prints the directory of an artifact kind

Adds `crates/core/src/space.rs`, the `space` command, and its topic. Builds [spec.md](../spec.md) whole apart from the
`expand` shared edit: `SpaceError`, `ResolveError`, `resolve`, `check_kind`, and `lexical` of Domain, and Interfaces.
Delivers `product:artifact-destination`, `product:artifact-location-overrides`, `product:artifact-kind-safety`,
`product:artifact-materialization-ownership`, `engineering:artifact-resolution-purity`,
`engineering:artifact-lexical-path`, and `engineering:artifact-operand-check`, under
`decision:agent-ready-operation/artifact-space/kind-line-break` and
`decision:agent-ready-operation/artifact-space/path-normalization`. The lookup is `space_dir` of
[exclude-lines.md](../../../../delivered/agent-ready-operation/extension-management/spec/exclude-lines.md); the
`[space]` layering is
[configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md),
Layering; the command row and its one-line stdout are the delivered
[command surface](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md) and
[output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md).

## Change

- `space.rs` holds `SpaceError`, `ResolveError`, and `resolve` as Domain gives them. `resolve` checks the kind first,
  before any workspace is located, then loads the configuration and answers `lexical(space_dir(...))`; it writes
  nothing.
- `CommandError` gains `Space(#[from] SpaceError)`, and `lib.rs` re-exports `SpaceError`, under
  `context/architecture/changes.md`, An error.
- `commands/space.rs` registers `space KIND` and makes one call to `space::resolve`. A kind error ends as
  `Termination::Command`, a configuration error as `Termination::Config`, each exit 1 with nothing on stdout; a path is
  written with its bytes and one `\n` through `output::bytes`, exit 0.
- `crates/core/topics/space.md` covers what spec.md, Interfaces, lists for the topic, and `root.md` references it.
- `crates/core/tests/root.rs` `REGISTERED` gains `space` in its sorted place, its length one more, as its comment asks
  of a newly visible command.
- `context/architecture/structure.md` gains the `space` row of spec.md, Domain.

## Acceptance

- Component tests of each row of spec.md's example table but the refused one, over fixture workspaces with a fixed own
  home and no other user known: stdout is the one line given and the exit is 0.
- Executable tests (`workspace:executable-test`): each of `../x`, `.x`, `a/b`, the empty kind, `a` followed by a line
  break, and `é` exits 1 with nothing on stdout and a stderr line naming the kind in `repr` form, run inside a
  workspace, outside any workspace, and in a workspace whose configuration does not parse.
- An executable test: a configuration that does not parse with kind `scores` exits 1 with nothing on stdout and the
  configuration error on stderr.
- A component test: the printed directory does not exist after the run, and no file of the fixture changes.
- Unit tests of `lexical`: `/ws/./a//b/` gives `/ws/a/b`, `/ws/.winter/../out` keeps the `..`, and `//srv/x` gives
  `/srv/x`.
- A component test: with `root` naming a symbolic link to a directory and `kinds.scores = "../out"`, the printed path
  keeps `<link>/../out`.
- The topic coverage and command-span unit tests of `crates/core/src/topics.rs` (`workspace:unit-test`), the exact-list
  root help test of `crates/core/tests/root.rs` (`workspace:component-test`), and the architecture tests
  (`workspace:architecture`) pass with `space`.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- Recorded parity scenarios: `space-scenarios`.
