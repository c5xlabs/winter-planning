---
name: declaration-violations
external: github:paul-gross/winter#450
depends-on:
  - declaration-load
  - log-probe-regex
---

# Semantic checks over loaded declarations

Adds `validate`, `Violation`, `Axis`, and `env_file` of [service-declarations.md](../spec/service-declarations.md),
Violations and Env file, static parse. Violations never fail `load`: `doctor-checks` reports them, and
`launch-environment` refuses a launch or restart for the rows marked *launch*. Delivers the bullet of
`product:tmux-launch-behavior` that diagnoses invalid local references, self-dependencies, and cycles, and the one
namespace of service names across both scopes of `product:tmux-terminal-services`. `max_rotations = 0` and
`retention_seconds = 0` are valid under `decision:running-environments/provider-tmux/log-mode-support`.

## Change

- `validate(decls, env_file)` returns every violation in the order of rows 1 to 11; a scope pass runs the project list,
  then the workspace list, unless the row says otherwise. Pure.
- Row 4 compiles a log probe's target with the translation of `log-probe-regex`; its error is `LogProbeRegex` with the
  cause.
- Row 10 resolves a dependency as local only when it has no `/` or starts with the list's scope name and `/`; any other
  is cross-scope and skipped. The first cycle of a depth-first walk in declaration order is reported as its node path
  with the first node repeated, at most one per list.
- Row 11 runs only when `env_file` is `Some`, as the row gives it.
- `env_file(files, root, decls)` reads `<root>/<env_file>` through `files.read` for both scopes: absent is `None`; a
  read error or non-UTF-8 content is `DeclarationError::Read` or `NotUtf8` naming the file; lines parse as Env file,
  static parse, gives, with no expansion.
- Cross-scope `depends_on`, a feature service's `<env>/<svc>` spelling, and cross-scope cycles are not checked.
- `validate`, `Violation`, `Axis`, and `env_file` are `pub` in `services/tmux/declarations.rs` and re-exported by name
  from `lib.rs` as sessions-and-launch.md, Visibility, gives, permanently, as `tmux_validate`, `TmuxViolation`,
  `TmuxAxis`, and `tmux_env_file`.

## Acceptance

- A unit test per `Violation` variant, and one over a file with a violation of every row, in row order.
- Unit tests: `max_rotations = 0` and `retention_seconds = 0` give no violation, and `-1` gives `MaxRotations` and
  `Retention`; the same target in the two scopes is no violation; a blank name is `BlankName` and not counted as a
  duplicate.
- Unit tests of row 10: `depends_on = ["workspace/db"]` in the workspace list is local; `"other/db"` in the project list
  is skipped; A → B → A is one `DependsOnCycle` with path `[A, B, A]`; a dependency on an interactive service is
  `DependsOnInteractive` without a health probe and nothing with one.
- Unit tests of row 11: a `url` target `${PORT}` that neither the env file nor `env` sets is `HealthVariable`;
  `${WINTER_X}` is not; a `log` probe is not checked; `None` skips the row.
- Unit tests of `env_file`: `export A=1`, `B="x y"`, `C='z'`, a comment, a line without `=`, and a repeated key parse to
  `A=1`, `B=x y`, `C=z` with the later value; `$A` stays literal; an absent file is `None`; non-UTF-8 content is
  `NotUtf8` naming the file.
- `cargo dev gate slice` exits 0.

## Out of scope

- Reporting violations: `doctor-checks`. Refusing a launch on a *launch* row: `launch-environment`.
- Bounding cross-scope dependencies at launch: `dependency-waits`.
