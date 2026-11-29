# Activation

The extension steps of bare `ws init`: projecting each adopted extension, retracting an opted-out one, the extension
lines of the exclude file, and the generated context file, with the events that report them and the pass contracts other
epics implement. They are the steps
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), System,
assigns to this epic; that file's run order, fan-out, `InitEvent`, and shape C lines hold unchanged, and its exit rule
holds with the exemptions below. The set and `adopts` are [extension-set.md](./extension-set.md); the manifest is
[extension-manifest.md](./extension-manifest.md). The `on_workspace_reconcile` hook is
`epic:agent-ready-operation/executable-extensions`' step, as
[init.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/init.md) assigns it, dispatched as
[lifecycle-hooks.md](../../executable-extensions/spec/lifecycle-hooks.md) gives, after `context_file::render`. No
activation record is kept (`decision:agent-ready-operation/extension-management/activation-ownership`). Reference
locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## System

```text
bootstrap::reconcile
  ├─ projects target                       (reconciliation.md)
  ├─ set := extensions::resolve            once, after the projects target
  ├─ standalone target
  │    ├─ fan-out 1: per standalone, on its worker: checkout::run; when every step was Ok and the standalone is a
  │    │            member of `extensions`: refresh_manifest, then activation::project
  │    ├─ fan-out 2, started after every standalone has finished: activation::project per Project member of
  │    │            `extensions` whose source exists         # reference: init_service.py:160,175-180
  │    ├─ set := extensions::resolve        again, so later steps see the standalones fan-out 1 cloned
  │    ├─ activation::retract per member of `opted_out` whose source exists, one at a time, in list order
  │    │                                    # reference: init_service.py:186-193
  │    ├─ workspace_exclude::finalize, each eligible's extra from exclude_lines::extra   (exclude-lines.md)
  │    ├─ overrides::check                  agent-model-resolution, through the contract below
  │    └─ context_file::render              (context-file.md)
  ├─ on_workspace_reconcile                 lifecycle-hooks.md, step 3a
  └─ agents_md::refresh                     (reconciliation.md)
# engineering:activation-transitions — every step recomputes from the snapshot; nothing persists between runs
```

## Domain

```rust
// crates/core/src/extensions/activation.rs — engineering:activation-transitions
// Each returns false when its step failed, as the reference's success flag; the caller ands it into the target's
// success. Err only for the sink's Termination, as in reconciliation.md.
pub(crate) fn project(ports: &Ports<'_>, workspace: &Workspace, extension: &Extension, emit: &mut Emit<'_>)
    -> Result<bool, Termination>;
pub(crate) fn retract(ports: &Ports<'_>, workspace: &Workspace, opted_out: &Extension, live: &[String],
    emit: &mut Emit<'_>) -> Result<bool, Termination>;
pub(crate) fn live_prefixes(ports: &Ports<'_>, workspace: &Workspace, set: &ExtensionSet) -> Vec<String>;
```

### Pass contracts

Declared here and implemented by the epics that depend on this one. Each pass receives the manifest activation loaded
for it and owes the events named; nothing else in a pass decides adoption.

```rust
// crates/core/src/extensions/passes.rs
pub(crate) enum PassOutcome {
    Done,       // every artifact current; its *Created, *Updated, *Removed events emitted
    Failed,     // a RepoError event emitted, repo the extension's name: a refused destination, which names the path
                // and stops the pass, or an I/O failure. The artifacts written before it were reported
    Abandoned,  // as Failed, and the agent pass is not run for the extension. project_skills returns it where the
                // reference's per-repository backstop ends the extension (harness-projection skills.md); the agent
                // pass, the last, never needs it
}
pub(crate) enum RetractOutcome {
    Done,       // every <prefix>-* artifact of that kind removed; a *Removed event, repo the opted-out name, each
    Failed,     // no event; the target ends with success false
    Stopped,    // an agent copy could not be removed: no event, the later agent directories left as they are, and
                // the target's success unchanged       # reference: agent_install.py:195-196,292-295
}

// epic:agent-ready-operation/harness-projection — crates/core/src/harness/
pub(crate) fn project_skills(ports: &Ports<'_>, workspace: &Workspace, e: &Extension, m: &ExtensionManifest,
    emit: &mut Emit<'_>) -> Result<PassOutcome, Termination>;     // owes SkillCreated, SkillUpdated, SkillRemoved,
                                                                  // ExtensionWarning (all-mode frontmatter `name`)
pub(crate) fn project_agents(ports: &Ports<'_>, workspace: &Workspace, e: &Extension, m: &ExtensionManifest,
    emit: &mut Emit<'_>) -> Result<PassOutcome, Termination>;     // owes AgentCreated, AgentUpdated, AgentRemoved,
                                                                  // AgentParseWarning, AgentRenderWarning
pub(crate) fn retract_skills(ports: &Ports<'_>, workspace: &Workspace, owner: &str, prefix: &str,
    emit: &mut Emit<'_>) -> Result<RetractOutcome, Termination>;  // Done or Failed; owes SkillRemoved
pub(crate) fn retract_agents(ports: &Ports<'_>, workspace: &Workspace, owner: &str, prefix: &str,
    emit: &mut Emit<'_>) -> Result<RetractOutcome, Termination>;  // Done, Failed, or Stopped; owes AgentRemoved

// epic:agent-ready-operation/agent-model-resolution — crates/core/src/agent_models/
pub(crate) fn check_overrides(ports: &Ports<'_>, workspace: &Workspace, set: &ExtensionSet, emit: &mut Emit<'_>)
    -> Result<(), Termination>;    // owes AgentOverrideWarning; never fails the target (agent_install.py:202-245)
```

### Report events

```rust
// crates/core/src/bootstrap.rs — Action gains; decision:agent-ready-operation/extension-management/reconciliation-report
SkillCreated,          // "skill_created"          location: the installed path   detail ""
SkillUpdated,          // "skill_updated"          location: the installed path   detail ""
SkillRemoved,          // "skill_removed"          location: the removed path     detail ""
AgentCreated,          // "agent_created"          location: the installed file   detail ""
AgentUpdated,          // "agent_updated"
AgentRemoved,          // "agent_removed"
ExcludeBlockCreated,   // "exclude_block_created"  repo "winter-extensions", location the exclude file, detail the block name
ExcludeBlockUpdated,   // "exclude_block_updated"
ExcludeBlockRemoved,   // "exclude_block_removed"
AgentsWinterUpdated,   // "agents_winter_updated"  repo "winter-extensions", location <root>/AGENTS.winter.md,
                       //                          detail the rendered names, sorted, joined by ", "
// the reference's, emitted by their owners:
ExtensionWarning,      // "extension_warning"      context-file.md; project_skills
AgentParseWarning,     // "agent_parse_warning"    project_agents
AgentRenderWarning,    // "agent_render_warning"   project_agents
AgentOverrideWarning,  // "agent_override_warning" check_overrides
HookRan,               // "hook_ran"               ../../executable-extensions/spec/lifecycle-hooks.md, Dispatch
// registered deviation, reconciliation-report: the reference's "extension_installed" is not emitted
```

`Finalized::Updated` of `workspace_exclude::finalize` gains `changes: Vec<(String, BlockChange)>`, with
`enum BlockChange { Created, Updated, Removed }`: each extension block whose lines differ from the file before, in file
order. In `ws init` its `WorkspaceExcludesUpdated` event is emitted as reconciliation.md states, then one
`ExcludeBlock*` event per change. `ws prune`'s `reaggregate` emits what
[prune.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/prune.md) gives, a single
`workspace_excludes_updated`, and no `ExcludeBlock*` event: the reconciliation-report decision covers `ws init` alone.

## Interfaces

### Projecting one extension

```text
# reference: modules/workspace/init_service.py:425-474; extension_symlink_service.py:55-104; agent_install.py:65-164
project(e)
  adopts(mode, e, Skills) false    -> nothing; true
  skill pass   m := manifest::load(e); Err -> RepoError repo e.name, Failed; else project_skills(e, m)
  agent pass   not run when the skill pass was Abandoned; else the manifest is loaded again, with the same failure
               handling, then project_agents(e, m)
  -> true when both passes are Done
# a manifest that fails to load is reported by each step that loads it: the two passes, the exclude lines, the context
# file, and the hook step, as in the reference
```

A standalone whose checkout failed is not projected (`init_service.py:445-454`). A member of `opted_out` and a
repository in no list are never projected.

### Retracting an opted-out repository

```text
# product:extension-reconciliation; reference: modules/workspace/init_service.py:186-193,476-481;
# extension_symlink_service.py:106-157; agent_install.py:166-200,275-295
live := live_prefixes: for each e of extensions, in order, the prefix the skill pass would project under:
          adopts(mode, e, Skills) false -> none; the manifest load fails -> none; else its resolved prefix
retract(r, live)
  adopts(mode, r, Retraction) false -> nothing; true
  p := r's resolved prefix; the manifest load fails -> nothing, no event, true     # silent reader, extension-manifest.md
  p overlaps any of live            -> nothing, no event, true
  retract_skills(r.name, p)         Failed: a removal or a directory read failed
  retract_agents(r.name, p)         run whatever retract_skills returned
                                    Failed: a directory could not be tested or listed
                                    Stopped: an agent copy could not be unlinked
  -> false when either is Failed
```

A removed entry or a changed prefix retracts nothing: no live extension and no opted-out entry names the old prefix.
What `ws prune` removes afterwards is prune.md's.

### Adoption off

```text
# product:extension-reconciliation; reference: the `none` returns of every service cited above
adopt_extensions = "none"   no projection, retraction, hook, or context file step reads anything; finalize writes
                            the winter-config block alone (managed-content.md); check_overrides still runs, as
                            agent-model-resolution gives it (reference: init_service.py:205-208)
                            -> every projected artifact, exclude block, and AGENTS.winter.md stays as it was
                            workspace skills are projected by the projects target, whatever the mode
```

### Non-failing RepoError events

reconciliation.md, Running `ws init` (line 113), ends the run 1 when any `RepoError` event was emitted. That rule holds
for every `RepoError` of these steps except the three below, which the reference reports while the step still succeeds
(`handlers/init_handler.py:47-51`: the exit comes from the targets' success flags alone). Each is emitted, and neither
the target's success nor the exit code changes:

| Site                                                                                    | Reference                                                 |
| --------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| Context file: a project repository's `load = "eager"`, rendered lazily                  | `modules/workspace/extension_agentsmd_service.py:287-295` |
| Context file: a manifest that fails to load, the row rendered under its kind's defaults | `modules/workspace/extension_agentsmd_service.py:340-347` |
| Exclude lines: a manifest that fails to load other than as `ExcludesDeclaration`        | `modules/workspace/extension_exclude_service.py:213-218`  |

### Text

```text
# wording is the binary's own; one line per event, through bootstrap::text
skill_created            [<repo>] skill created: <location>
skill_updated            [<repo>] skill updated: <location>
skill_removed            [<repo>] skill removed: <location>
agent_created            [<repo>] agent created: <location>
agent_updated            [<repo>] agent updated: <location>
agent_removed            [<repo>] agent removed: <location>
exclude_block_created    [<repo>] exclude block <detail> created
exclude_block_updated    [<repo>] exclude block <detail> updated
exclude_block_removed    [<repo>] exclude block <detail> removed
agents_winter_updated    [<repo>] AGENTS.winter.md updated: <detail>
extension_warning        stderr [<repo>] extension warning: <detail>
agent_parse_warning, agent_render_warning, agent_override_warning   [<repo>] <action> <detail>, stdout
hook_ran                 [<repo>] <detail> ran       # reference: modules/workspace/init_reporter.py:94-95
```

An artifact a run leaves unchanged emits nothing, so a repeat of an unchanged run emits no `Skill*`, `Agent*`,
`ExcludeBlock*`, or `AgentsWinterUpdated` event; `HookRan` and the warnings repeat on every run.

## Flows

### Changing the set

```text
# product:extension-reconciliation; lines abbreviated to the extension events
add `kit` (manifest, 2 skills, 1 agent)        ws init again, nothing changed
[kit] skill created: .claude/skills/kit-a        (no Skill*, Agent*, ExcludeBlock*, or
[kit] skill created: .claude/skills/kit-b         AgentsWinterUpdated event)
[kit] skill created: .codex/skills/kit-a …
[kit] agent created: .claude/agents/kit-rev.md …
[winter-extensions] workspace excludes updated: kit
[winter-extensions] exclude block kit created
[winter-extensions] AGENTS.winter.md updated: kit

set `extension = false` on kit                  remove kit's entry
[kit] skill removed: .claude/skills/kit-a …     [winter-extensions] workspace excludes updated: cleared
[kit] agent removed: .claude/agents/kit-rev.md  [winter-extensions] exclude block kit removed
[winter-extensions] workspace excludes updated: kit   # kit's skills and agents stay; ws prune, prune.md
[winter-extensions] exclude block kit updated
# opt-out: kit's block keeps its path line alone (exclude-lines.md)
# both: AGENTS.winter.md is rewritten without kit's row while another row renders; with no row left it stays as it
# was (decision:agent-ready-operation/extension-management/context-file-retention)
```

## Open questions

- Retraction failures are silent in the reference (`init_service.py:186-193`, `agent_install.py:195-196,292-295`): a
  failed skill removal or agent directory read ends the run 1 with only `✗ standalone/ failed` to show, and an agent
  copy that cannot be unlinked stops agent retraction with no message and no failure. Engineering pins both with
  recorded scenarios before deciding whether the binary may name the cause, which `decision:visible-gap-policy` would
  need registered.
