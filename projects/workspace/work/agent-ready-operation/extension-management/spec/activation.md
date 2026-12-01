# Activation

This epic's steps of bare `ws init`: the extension lines of the exclude file and the generated context file, with the
events that report them. They run at the end of the standalone target of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), whose run
order, fan-out, `InitEvent`, and shape C lines hold unchanged, and whose exit rule holds with the exemptions below. The
set and `adopts` are [extension-set.md](../../extension-declarations/spec/extension-set.md); the manifest is
[extension-manifest.md](../../extension-declarations/spec/extension-manifest.md). No activation record is kept
(`decision:agent-ready-operation/activation-ownership`). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

Other epics add their own steps to the same run, each placed against the delivered steps: harness-projection projects
and retracts skills and agents earlier in the standalone target, agent-model-resolution checks agent overrides after the
exclude file, and executable-extensions runs the workspace hook after the target. None of them is called from here.
reconciliation.md's row giving "Extension projection, retraction, `AGENTS.winter.md`, hooks" to this epic after the
standalone's pin is overtaken: projection and retraction are harness-projection's `init-steps.md`, `AGENTS.winter.md` is
the target's last step below, not a per-pin step, and hooks are executable-extensions' `lifecycle-hooks.md`.

## System

```text
standalone target                          (reconciliation.md)
  ├─ …                                     the fan-outs and the second extensions::resolve (extension-set.md)
  ├─ workspace_exclude::finalize           each eligible's extra from exclude_lines::extra   (exclude-lines.md)
  └─ context_file::render                  the target's last step   (context-file.md)
# engineering:activation-transitions — every step recomputes from the snapshot; nothing persists between runs
# reference order: init_service.py:139-221
```

## Domain

### Report events

```rust
// crates/core/src/bootstrap.rs — Action gains; decision:agent-ready-operation/reconciliation-report
ExcludeBlockCreated,   // "exclude_block_created"  repo "winter-extensions", location the exclude file, detail the block name
ExcludeBlockUpdated,   // "exclude_block_updated"
ExcludeBlockRemoved,   // "exclude_block_removed"
AgentsWinterUpdated,   // "agents_winter_updated"  repo "winter-extensions", location <root>/AGENTS.winter.md,
                       //                          detail the rendered names, sorted, joined by ", "
// ExtensionWarning, which context-file.md emits, is extension-set.md's, Shared report event
// registered deviation, reconciliation-report: the reference's "extension_installed" is not emitted
```

`Finalized::Updated` of `workspace_exclude::finalize` gains `changes: Vec<(String, BlockChange)>`, with
`enum BlockChange { Created, Updated, Removed }`: each extension block, a `<name>` block of
[managed-content.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md) other than
`winter-config`, whose lines differ from the file before; the blocks of the new file in its order, then the removed
blocks in the old file's order. In `ws init` its `WorkspaceExcludesUpdated` event is emitted as reconciliation.md
states, then one `ExcludeBlock*` event per change, also on the path where the standalone target is skipped and
`finalize` runs alone (`modules/workspace/init_service.py:139-150`). `ws prune`'s `reaggregate` emits what
[prune.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/prune.md) gives, a single
`workspace_excludes_updated`, and no `ExcludeBlock*` event: the reconciliation-report decision covers `ws init` alone.

## Interfaces

### Adoption off

```text
# product:extension-reconciliation; reference: the `none` returns of the services cited in exclude-lines.md and
# context-file.md
adopt_extensions = "none"   the context file step reads nothing; finalize writes the winter-config block alone
                            (managed-content.md)
                            -> every exclude block and AGENTS.winter.md stays as it was
```

### Non-failing RepoError events

reconciliation.md, Running `ws init`, its exit rule, ends the run 1 when any `RepoError` event was emitted. That rule
holds for every `RepoError` of these steps except the three below, which the reference reports while the step still
succeeds (`handlers/init_handler.py:47-51`: the exit comes from the targets' success flags alone). Each is emitted, and
the step still answers true, so the event alone changes neither the target's success nor the exit code. Another step
that loads the same manifest reports its own failure under its own rule: the skill and agent passes of
harness-projection and the hook dispatch of executable-extensions fail the target on it, as the reference does:

| Site                                                                                    | Reference                                                 |
| --------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| Context file: a project repository's `load = "eager"`, rendered lazily                  | `modules/workspace/extension_agentsmd_service.py:287-295` |
| Context file: a manifest that fails to load, the row rendered under its kind's defaults | `modules/workspace/extension_agentsmd_service.py:340-347` |
| Exclude lines: a manifest that fails to load other than as `ExcludesDeclaration`        | `modules/workspace/extension_exclude_service.py:213-218`  |

### Text

```text
# wording is the binary's own; one line per event, through bootstrap::text
exclude_block_created    [<repo>] exclude block <detail> created
exclude_block_updated    [<repo>] exclude block <detail> updated
exclude_block_removed    [<repo>] exclude block <detail> removed
agents_winter_updated    [<repo>] AGENTS.winter.md updated: <detail>
```

An artifact a run leaves unchanged emits nothing, so a repeat of an unchanged run emits no `ExcludeBlock*` or
`AgentsWinterUpdated` event; the warnings repeat on every run.

## Flows

### Changing the set

```text
# product:extension-reconciliation; lines abbreviated to this epic's events
add `kit` (manifest)                            ws init again, nothing changed
[winter-extensions] workspace excludes updated: kit     (no ExcludeBlock* or AgentsWinterUpdated event)
[winter-extensions] exclude block kit created
[winter-extensions] AGENTS.winter.md updated: kit

set `extension = false` on kit                  remove kit's entry
[winter-extensions] workspace excludes updated: kit     [winter-extensions] workspace excludes updated: cleared
[winter-extensions] exclude block kit updated           [winter-extensions] exclude block kit removed
# opt-out: kit's block keeps its path line alone (exclude-lines.md)
# both: AGENTS.winter.md is rewritten without kit's row while another row renders; with no row left it stays as it
# was (decision:agent-ready-operation/extension-management/context-file-retention)
```
