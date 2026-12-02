---
name: exclude-lines-wiring
external: github:paul-gross/winter#575
depends-on:
  - extra-callback
  - exclude-lines
  - epic:agent-ready-operation/extension-declarations
code:
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
  - winter-workspace/crates/core/src/env_create.rs::init_all
  - winter-workspace/crates/core/src/prune.rs::reaggregate
  - winter-workspace/crates/core/src/prune.rs::run
  - winter-workspace/crates/core/src/process.rs::Invocation
  - winter-workspace/crates/core/src/context.rs::Context
  - winter-workspace/crates/core/src/commands/ws/init.rs::run
  - winter-workspace/crates/core/src/commands/ws/prune.rs::run
  - winter-workspace/crates/cli/src/main.rs::main
---

# Write each extension's exclude lines from `ws init` and `ws prune`

Passes `exclude_lines::extra` as `finalize`'s callback in bare `ws init` and in `ws prune`'s `reaggregate`, in one
change, as [exclude-lines.md](../spec/exclude-lines.md), `ws prune`, requires so that neither command strips what the
other writes. Builds the `finalize` row of [activation.md](../spec/activation.md), System, the `reaggregate` of
exclude-lines.md, Domain, and its `ws prune` section, and the binary's `Homes`. Delivers `product:extension-assets`
(declarations applied whole, a malformed `[excludes]` failing `ws init`, removed declarations removing only their
lines), the exclude half of `product:extension-reconciliation`' second, third, and fourth bullets (disabling context
alone keeps the exclude lines), and `engineering:activation-transitions` for exclude blocks.

## Change

- `Invocation` gains `homes: Homes`; `main.rs` builds it once beside the environment snapshot, `own` from
  `std::env::home_dir()` and `user` through `libc::getpwnam_r`, as exclude-lines.md, Domain, gives it; `Context` hands
  it to commands. `context/standards/rust.md`'s list of files holding `unsafe` names `main.rs` and its block. Every
  other `Invocation` construction, in the tests and test support, passes one of its own.
- Bare `ws init`, and the workspace part of `ws init --all`, call `finalize` with a callback that finds each eligible
  repository's `Extension` by name in the set the second `extensions::resolve` bound, and returns `extra(…)` for it. The
  `bool` is anded into the standalone target's success. The callback searches all three lists, so an opted-out
  standalone's `extra` answers `([], true)`. The finalize-alone path calls no callback.
- `reaggregate` takes `homes` and `emit` as the spec gives it, and calls `extra` per eligible repository the same way,
  each `Extension` from the set the survey resolved: `ws prune` resolves no second time. `ws prune` writes each
  `RepoError` it emits through `bootstrap::text` before reaggregate's own line, or under `--json` as shape C events
  before the document. A `false` makes `excludes_updated` false; the exit stays 0.
- `adopt_extensions = "none"` calls no `extra` from either command, so extension blocks stay as they are.
- `context/architecture/structure.md`: `bootstrap.rs` and `prune.rs` may call `extensions::exclude_lines`; the
  composition-root text names `Homes`.

## Acceptance

- Component tests of bare `ws init` with fixture extensions:
  - an adopted standalone whose manifest declares `[excludes] paths = ["/cache/"]` gets a block of its path line, the
    nine globs of its prefix, and `/cache/`; exit 0;
  - dropping `/cache/` from the manifest and running again removes that line alone; a user line outside every block and
    the other blocks are unchanged;
  - `load = "none"` on its entry keeps its globs and declared lines;
  - `extension = false` on it leaves its block the path line alone and its checkout and files in place;
  - a malformed `[excludes]` gives a `RepoError` naming the repository, its block the path line alone, `standalone/`
    completed false, every other block written, and exit 1;
  - a manifest that is not TOML gives a `RepoError` naming the repository and the path line alone; the run's exit is not
    asserted, since the skill pass of `epic:agent-ready-operation/harness-projection` fails the target on the same
    manifest (activation.md, Non-failing RepoError events), and `extra` answering true is `exclude-lines`' test;
  - with `adopt_extensions = "none"` after a run under `winter`, every block keeps its globs and declared lines;
  - a space kind configured under the workspace gives its rule, and no directory of it is created.
- Component tests of `ws prune --force` after an orphan's removal: a declared extension's block keeps its globs and
  declared lines; with a malformed `[excludes]`, the `RepoError` comes before reaggregate's line, `excludes_updated` is
  false under `--json` where the event precedes the document, and the exit is 0.
- An executable test: the binary run with `HOME` set to a directory under the fixture workspace and a space kind written
  `~/art` writes the rule of that directory.
- Every recorded scenario replays unchanged: each fixture standalone declares `extension = false`.
- `cargo dev gate full` exits 0.

## Out of scope

- Reporting which blocks changed: `exclude-block-events`.
- The generated context file: `context-file`.
- Skill and agent projection, which the globs cover: `epic:agent-ready-operation/harness-projection`.
