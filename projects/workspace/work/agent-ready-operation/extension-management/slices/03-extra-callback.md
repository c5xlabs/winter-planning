---
name: extra-callback
external: github:paul-gross/winter#573
code:
  - winter-workspace/crates/core/src/workspace_exclude.rs::Eligible
  - winter-workspace/crates/core/src/workspace_exclude.rs::finalize
  - winter-workspace/crates/core/src/bootstrap.rs::eligible
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
  - winter-workspace/crates/core/src/prune.rs::reaggregate
---

# `finalize` takes each block's extra lines from a callback

Reshapes the delivered `finalize` into the seam the exclude lines plug into: `Eligible` loses `extra`, the lines come
from a typed `Extra` callback, and the `winter-config` block is written by its own update before any callback runs.
Builds the `Extra` and `finalize` of [exclude-lines.md](../spec/exclude-lines.md), Domain, and its order of writes.
Delivers the preservation half of `engineering:exclude-authority` and of `product:extension-reconciliation`' last
bullet, and the partial-run repair of `engineering:activation-transitions`. Until `exclude-lines-wiring` lands, every
caller passes a callback returning `([], true)`, so each block keeps today's lines.

## Change

- `workspace_exclude.rs` gains `pub type Extra<'a>`; `finalize` takes `extra: &mut Extra<'_>` and answers
  `Result<Result<(Finalized, bool), GitFailure>, Termination>`.
- Once the file is located for writing, `finalize` writes the `winter-config` block by one update. Under any mode but
  `none` it then calls `extra` per eligible repository, in order, and writes the extension blocks, each the path line
  then the callback's lines, by a second update. The `bool` is the and of every callback's; under `none`, with no
  eligible repository, or with `NotARepository`, no callback runs and it is true. A callback's `Err` is returned at
  once, before the second update.
- `bootstrap::eligible` no longer fills `extra`. Bare `ws init` passes `|_| Ok((vec![], true))` and ands the `bool` into
  the standalone target's success. `prune::reaggregate` passes the same callback and answers what `finalize` answers,
  the answer type of exclude-lines.md, Domain; its parameters stay as they are. `prune`'s run returns the outer
  `Termination`, reads the `Finalized` as before, and ands the `bool` into `excludes_updated`.
- `context/architecture/structure.md`: the `workspace_exclude.rs` row names `Extra`.

## Acceptance

- Component tests of `finalize` with real git in the isolated tree:
  - a callback is called once per eligible repository, in order, and the file already holds `winter-config` when it
    runs; its lines follow the path line in that repository's block;
  - under `none`, or at a root without `.git`, no callback runs, and under `none` `winter-config` alone is written;
  - one callback returning `false` makes the `bool` false while every block is still written;
  - a callback returning `Err` makes `finalize` return it, with `winter-config` written and the extension blocks as they
    were; a second `finalize` with a succeeding callback writes them;
  - a user line outside every block, and a block whose begin marker has no end marker, which runs to end of file as
    managed-content.md gives, are kept byte for byte.
- The existing `ws init` and `ws prune` tests pass unchanged: each block holds its path line alone.
- `cargo dev gate full` exits 0.

## Out of scope

- The callback that computes the lines, and `reaggregate`'s `homes` and `emit`: `exclude-lines-wiring`. Its `set` comes
  with `epic:agent-ready-operation/extension-declarations`.
- Reporting which blocks changed: `exclude-block-events`.
