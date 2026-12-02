---
name: context-file
external: github:paul-gross/winter#576
depends-on:
  - epic:agent-ready-operation/extension-declarations
code:
  - winter-workspace/crates/core/src/bootstrap.rs::Action
  - winter-workspace/crates/core/src/bootstrap.rs::text
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
---

# Render `AGENTS.winter.md` as the standalone target's last step

Adds `extensions::context_file::render` and calls it from bare `ws init` after the exclude file, with the
`AgentsWinterUpdated` event. Builds [context-file.md](../spec/context-file.md) whole, the `context_file::render` row of
[activation.md](../spec/activation.md), System, the `AgentsWinterUpdated` rows of its Report events and Text, its
Adoption off for the context file, and the two context-file rows of its Non-failing RepoError events. Delivers
`product:declared-contributions`, `product:harness-context-entry`, `engineering:context-write-authority`, and the
context-row half of `product:extension-reconciliation`, under
`decision:agent-ready-operation/extension-management/context-file-retention`,
`decision:agent-ready-operation/legacy-shim`, and `decision:reference-crashes`. The set, `adopts`, the manifest, and
`ExtensionWarning` are `epic:agent-ready-operation/extension-declarations`'.

## Change

- `crates/core/src/extensions/context_file.rs` holds `CONTEXT_FILE`, `RowKind`, `Row`, and `render` as the spec gives
  them: under `none` it reads and writes nothing; it picks candidates from `extensions` then `context_only` whose source
  exists, filtered by `adopts(mode, r, Context)`; selects the entry; loads the manifest; resolves the load, the project
  routing by path under `<root>/projects`, and the row; and builds the file content in the spec's order.
- An explicitly requested entry that is missing emits `ExtensionWarning`; a manifest load failure and an eager load on a
  project each emit a `RepoError` that leaves `render`'s answer true. A failed write, or an existing file that is not
  UTF-8, emits a `RepoError` repo `winter-extensions`, `AGENTS.winter.md — <cause>`, writes nothing, and answers false.
- No row leaves the file as it was, with no event. Content equal to the file writes nothing. Otherwise one update
  through the file port and an `AgentsWinterUpdated` event, detail the rendered names sorted and joined by ", ".
- `Action` gains `AgentsWinterUpdated`, wire name `agents_winter_updated`, stdout row
  `[<repo>] AGENTS.winter.md updated: <detail>`.
- Bare `ws init` calls `render` with the set of the second resolve as the standalone target's last step, after
  `finalize`, and ands its answer into the target's success. Nothing reads, writes, or removes `CLAUDE.winter.md`.
- `context/architecture/structure.md` gains the `extensions/context_file.rs` row; `bootstrap.rs` may call it.

## Acceptance

- Unit tests of the rows over the in-memory file port:
  - an eager standalone with `index.md` renders `- **kit**: @<relative>/index.md`; without `index.md` but with
    `AGENTS.md`, that file; with neither, `context/index.md`;
  - `load` from the entry, else the manifest, else the kind's default: a standalone defaults to `Eager`, a project to a
    `Project` row; a lazy row ends in " — " and the manifest's description when it sets one;
  - a project row is `` - **<name>**: `<env>/<name>/<entry>` `` and never names `projects/<name>`; a standalone whose
    location is under `projects/` renders as a project row;
  - a project with `load = "eager"` renders its `Project` row, emits one `RepoError`, and `render` answers true;
  - an entry set and missing emits one `ExtensionWarning` listing the candidates tried, and no row; an unset entry with
    no candidate file emits nothing and gives no row;
  - a manifest that fails to load emits one `RepoError`, the row renders at the kind's default without a description,
    and `render` answers true;
  - `load = "none"` on the entry, an opted-out repository, and a source outside the root give no row.
- Unit tests of the file: the header, eager rows, a blank line, lazy rows, a blank line, the `<env>` line and a blank
  line, then project rows, each group sorted by name, the blank lines only between groups that exist, ending in one
  `\n`.
- Component tests of bare `ws init`:
  - a first run writes the file and emits `agents_winter_updated` with the sorted names, and the text row on stdout; an
    unchanged repeat writes nothing and emits no such event;
  - opting one of two extensions out rewrites the file without its row; opting the last one out leaves the file byte for
    byte, with no event;
  - with `adopt_extensions = "none"` an existing file stays byte for byte, and none is created;
  - with `AGENTS.winter.md` a directory, or a file that is not UTF-8, the run emits the `RepoError`, completes
    `standalone/` false, and exits 1; an eager-on-project `RepoError` alone leaves exit 0. The manifest-load case is
    asserted on `render`'s answer above, not on the exit: the skill pass of
    `epic:agent-ready-operation/harness-projection` fails the target on the same manifest;
  - an authored `AGENTS.md` without the safety block, `CLAUDE.md`, `AGENTS.local.md`, `.claude/settings.json`, and a
    `CLAUDE.winter.md` keep their bytes across every case above, and an absent `CLAUDE.winter.md` stays absent.
- Every recorded scenario replays unchanged: no fixture repository delivers context.
- `cargo dev gate full` exits 0.

## Out of scope

- The safety block in `AGENTS.md` and the `CLAUDE.md` shim: `epic:parallel-workspaces/workspace-bootstrap`.
- How each harness reads the file: [context-entry.md](../spec/context-entry.md), informative.
