---
name: membership-over-set
external: github:paul-gross/winter#566
depends-on:
  - extension-set
  - epic:parallel-workspaces/coordinated-git
code:
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
  - winter-workspace/crates/core/src/bootstrap.rs::extension
  - winter-workspace/crates/core/src/bootstrap.rs::eligible
  - winter-workspace/crates/core/src/prune.rs::survey
  - winter-workspace/crates/core/src/prune.rs::scan
  - winter-workspace/crates/core/src/prune.rs::stale_blocks
  - winter-workspace/crates/core/src/prune.rs::reaggregate
  - winter-workspace/crates/core/src/status.rs::gather
---

# `ws init`, `ws prune`, and `ws status` read membership from the set

Re-expresses the membership tests delivered with `ws init`, `ws prune`, and `ws status` over `extensions::resolve`, as
the table of sites in [extension-set.md](../spec/extension-set.md), Domain, gives them, and wires the two resolutions of
`ws init` into `bootstrap::reconcile`. The sites are the standalone target of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), the eligible
names and `reaggregate` of [prune.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/prune.md), and
`workspace.extensions` of [status.md](../../../../delivered/parallel-workspaces/coordinated-git/spec/status.md).
Delivers the `ws status --json` bullet of `product:extension-inventory`, the first bullet of
`product:extension-activation` (an opted-out repository stays in every repository operation), and the one rule set per
configuration snapshot of `engineering:contribution-provenance`. Observable results are unchanged except `ws status` for
a double declaration whose project entry sets `extension = false`, which now leaves the name out, as the reference does
(extension-set.md, Domain).

## Change

- `bootstrap::reconcile_loaded` calls `resolve` after the projects target and runs the standalone target when that set
  holds any standalone, or any project in one of its three lists. It calls `resolve` again after the standalone fan-out,
  whether or not the target ran, and keeps that second set bound for the rest of the run, for the extension steps other
  epics add; `eligible` reads it. `reconcile_loaded` takes the invocation's `diagnostics` and the `sink` in place of
  `emit`, and hands each delivered step an `Emit` built over the two, as extension-set.md, Domain, gives it.
- `bootstrap::eligible` takes the set and answers the standalones whose location exists, members of `extensions` and of
  `opted_out` alike, in the merged order of their entries, then the `Project` members of `extensions`, with the root
  confinement it applies today. `bootstrap::extension` and `projects_only` are removed.
- `ws prune` resolves once, in `prune::survey` once a `--json` request without `--force` or `--dry-run` is refused, and
  keeps the set with the survey. `prune::scan` takes the set: `stale_blocks` treats as eligible every declared
  standalone, existing or not, then the `Project` members of `extensions`. `reaggregate` takes the survey's set and
  builds its eligible list from it, so a removal run resolves nothing again (extension-set.md, Domain: every other
  command resolves once).
- `status::gather` resolves once, passes the set to `prune::scan`, and fills `workspace.extensions` with the names of
  the `Standalone` members of `extensions`, in merged order.
- `crates/core/topics/ws/status.md` says that `workspace.extensions` names the standalones that act as extensions, from
  the configuration alone, and leaves out a standalone that it or a project entry of the same name opts out with
  `extension = false`.
- After it, no file under `crates/core/src` outside `extensions.rs` and `extensions/` names `winter-ext.toml`.

## Acceptance

- Component tests of `ws init`:
  - a workspace whose only repository is a manifest-less project with neither `load` nor `entry` emits no standalone
    target event, and still finalizes the exclude file with no eligible block.
  - the same project with `winter-ext.toml` added before a second run: that run emits the standalone target and writes
    the project's exclude block.
  - a standalone with `extension = false` is cloned, and its exclude block holds its path line, as before the change.
  - a standalone the run clones gets its exclude block in the same run.
  - standalones `a`, with `extension = false`, then `b`, both checked out: a first run writes `a`'s block before `b`'s,
    as before the change.
- Component tests of `ws prune`: a block named after a standalone with `extension = false`, or after a standalone whose
  checkout is missing, is no `standalone_clone` candidate; a block named after a project that no longer holds
  `winter-ext.toml` is one; the refresh after a removal keeps the blocks of the existing standalones and of the project
  extensions.
- Component tests of the `ws status` snapshot, `workspace.extensions`:
  - `kit` declared as standalone and as project, the project entry setting `extension = false`: `kit` is absent.
  - `kit` so declared with neither entry opting out: `kit` appears once.
  - a standalone with `extension = false` is absent; a manifest-less standalone under `adopt_extensions = "none"` is
    listed; a project holding `winter-ext.toml` is not listed.
- A component test with a `ReadFiles` that counts `is_file` calls on paths ending in `winter-ext.toml`, over a fixture
  that declares N repository names: a `ws status` snapshot makes N, a `ws prune` survey followed by a removal run makes
  N, and a `ws init` reconciliation makes 2N.
- A recorded scenario `ws-status/double-declaration-opted-out`, `kit` declared as standalone and as project with the
  project entry setting `extension = false`, replays with `workspace.extensions` empty.
- `grep -rln 'winter-ext.toml' crates/core/src` lists only `crates/core/src/extensions.rs` and files under
  `crates/core/src/extensions/`.
- `workspace:manual-ws-init`, `workspace:manual-ws-prune`, and `workspace:manual-ws-status` end as they state.
- `cargo dev gate full` exits 0: every recorded `ws-init`, `ws-prune`, and `ws-status` scenario replays unchanged.

## Out of scope

- The extension steps of `ws init` that read the second set: `epic:agent-ready-operation/harness-projection`,
  `epic:agent-ready-operation/extension-management`, `epic:agent-ready-operation/agent-model-resolution`, and
  `epic:agent-ready-operation/executable-extensions`.
- The exclude lines an eligible block gains beyond its path line: `epic:agent-ready-operation/extension-management`.
