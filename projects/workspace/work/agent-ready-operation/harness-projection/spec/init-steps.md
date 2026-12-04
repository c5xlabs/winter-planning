# Projection in `ws init`

This epic's steps of bare `ws init`: projecting each adopted extension's skills and agents, and retracting those of an
opted-out repository, with the events that report them. They run inside the standalone target of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), whose run
order, fan-out, `InitEvent`, shape C lines, and exit rule hold unchanged. The set, `adopts`, and the two resolutions
`ws init` makes are
[extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md); the
manifest is
[extension-manifest.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-manifest.md);
the passes are [skills.md](./skills.md) and [agents.md](./agents.md). This epic's step in the projects target, workspace
skills, is skills.md's, Workspace skills. The exclude lines and the generated context file, later in the same target,
are `epic:agent-ready-operation/extension-management`'s. No projection record is kept
(`decision:agent-ready-operation/activation-ownership`). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## System

```text
standalone target                          (reconciliation.md)
  ├─ fan-out 1: per standalone, on its worker, after checkout::run: when every step was Ok and the standalone is a
  │            member of `extensions`: refresh_manifest, then project
  ├─ fan-out 2, started after every standalone has finished: project per Project member of `extensions` whose source
  │            exists                     # reference: init_service.py:160,175-180
  ├─ the second extensions::resolve       extension-set.md
  ├─ retract per member of `opted_out` whose source exists, one at a time, in list order, against live_prefixes of
  │            that set                   # reference: init_service.py:186-193
  │            a failure is silent, as in the reference: a failed skill removal or agent directory read ends the
  │            run 1 with only "✗ standalone/ failed" to show, and an agent copy that cannot be unlinked stops agent
  │            retraction with no message and no failure (decision:visible-gap-policy; agent_install.py:195-196,
  │            292-295)
  └─ workspace_exclude::finalize and the target's later steps
# engineering:projection-transitions — every step recomputes from the snapshot; nothing persists between runs
```

## Domain

The types below, the passes' outcomes and the report events, are the epic's seam with skills.md's harness constants:
they land first, before the passes that return and emit them.

```rust
// crates/core/src/harness/init_steps.rs — product:projection-reconciliation
// Each returns false when its step failed, as the reference's success flag; the caller ands it into the target's
// success. Err only for the sink's Termination, as in reconciliation.md.
pub(crate) fn project(ports: &Ports<'_>, workspace: &Workspace, extension: &Extension, emit: &mut Emit<'_>)
    -> Result<bool, Termination>;
// diagnostics and sink: the invocation's, which reconcile hands these two calling-thread steps (extension-set.md,
// Domain); their WARNING log records are written through diagnostics, and retract's events through
// sink(&event, diagnostics) (decision:parallel-workspaces/workspace-configuration/domain-reporting)
pub(crate) fn retract(ports: &Ports<'_>, workspace: &Workspace, opted_out: &Extension, live: &[String],
    diagnostics: &mut Diagnostics<'_>, sink: &mut InitSink<'_>) -> Result<bool, Termination>;
pub(crate) fn live_prefixes(ports: &Ports<'_>, workspace: &Workspace, set: &ExtensionSet,
    diagnostics: &mut Diagnostics<'_>) -> Vec<String>;
```

### Passes

Each pass receives the manifest `project` loaded for it and owes the events named; nothing else in a pass decides
adoption.

```rust
// crates/core/src/harness.rs
pub(crate) enum PassOutcome {
    Done,       // every artifact current; its *Created, *Updated, *Removed events emitted
    Failed,     // a RepoError event emitted, repo the extension's name: a refused destination, which names the path
                // and stops the pass, or an I/O failure. The artifacts written before it were reported
    Abandoned,  // as Failed, and the agent pass is not run for the extension. project_skills returns it where the
                // reference's per-repository backstop ends the extension (skills.md); the agent pass, the last,
                // never needs it
}
pub(crate) enum RetractOutcome {
    Done,       // every <prefix>-* artifact of that kind removed; a *Removed event, repo the opted-out name, each
    Failed,     // no RepoError event; removals before the failure were reported; the target ends with success false
    Stopped,    // an agent copy could not be removed: no event, the later agent directories left as they are, and
                // the target's success unchanged       # reference: agent_install.py:195-196,292-295
}

// skills.md
pub(crate) fn project_skills(ports: &Ports<'_>, workspace: &Workspace, e: &Extension, m: &ExtensionManifest,
    emit: &mut Emit<'_>) -> Result<PassOutcome, Termination>;     // owes SkillCreated, SkillUpdated, SkillRemoved,
                                                                  // ExtensionWarning (all-mode frontmatter `name`)
pub(crate) fn retract_skills(ports: &Ports<'_>, workspace: &Workspace, owner: &str, prefix: &str,
    emit: &mut Emit<'_>) -> Result<RetractOutcome, Termination>;  // Done or Failed; owes SkillRemoved
// agents.md
pub(crate) fn project_agents(ports: &Ports<'_>, workspace: &Workspace, e: &Extension, m: &ExtensionManifest,
    emit: &mut Emit<'_>) -> Result<PassOutcome, Termination>;     // owes AgentCreated, AgentUpdated, AgentRemoved,
                                                                  // AgentParseWarning, AgentRenderWarning
pub(crate) fn retract_agents(ports: &Ports<'_>, workspace: &Workspace, owner: &str, prefix: &str,
    emit: &mut Emit<'_>) -> Result<RetractOutcome, Termination>;  // Done, Failed, or Stopped; owes AgentRemoved
```

### Report events

```rust
// crates/core/src/bootstrap.rs — Action gains; decision:agent-ready-operation/reconciliation-report
SkillCreated,          // "skill_created"          location: the installed path   detail ""
SkillUpdated,          // "skill_updated"          location: the installed path   detail ""
SkillRemoved,          // "skill_removed"          location: the removed path     detail ""
AgentCreated,          // "agent_created"          location: the installed file   detail ""
AgentUpdated,          // "agent_updated"
AgentRemoved,          // "agent_removed"
// the reference's:
AgentParseWarning,     // "agent_parse_warning"    project_agents
AgentRenderWarning,    // "agent_render_warning"   project_agents
```

`ExtensionWarning`, which `project_skills` emits, is
[extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md)'s, Shared
report event.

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
# a manifest that fails to load is reported by each step that loads it, as in the reference: the two passes here, and
# the exclude lines, the context file, and the hook step of the epics that own them
```

A standalone whose checkout failed is not projected (`init_service.py:445-454`). A member of `opted_out` and a
repository in no list are never projected.

### Retracting an opted-out repository

```text
# product:projection-reconciliation; reference: modules/workspace/init_service.py:186-193,476-481;
# extension_symlink_service.py:106-157; agent_install.py:166-200,275-295
live := live_prefixes: for each e of extensions, in order, the prefix the skill pass would project under:
          adopts(mode, e, Skills) false -> none; the manifest load fails -> none, and a WARNING log record naming
          e and the cause when it is HooksNotTable; else its resolved prefix
retract(r, live)
  adopts(mode, r, Retraction) false -> nothing; true
  p := r's resolved prefix; the manifest load fails -> nothing, no event, true     # silent reader, extension-manifest.md
                                    HooksNotTable: and a WARNING log record naming r and the cause
                                    # decision:reference-crashes: the reference ends ws init there
                                    # (extension_symlink_service.py:121-124, init_service.py:190-191)
  p overlaps any of live            -> nothing, no event, true
  retract_skills(r.name, p)         Failed: a removal or a directory read failed
  retract_agents(r.name, p)         run whatever retract_skills returned
                                    Failed: a directory could not be tested or listed
                                    Stopped: an agent copy could not be unlinked
  -> false when either is Failed
```

A removed entry or a changed prefix retracts nothing: no live extension and no opted-out entry names the old prefix.
What `ws prune` removes afterwards is
[prune.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/prune.md)'s.

### Adoption off

```text
# product:projection-reconciliation; reference: the `none` returns of every service cited above
adopt_extensions = "none"   no projection or retraction step reads anything
                            -> every projected skill and agent copy stays as it was
                            workspace skills are projected by the projects target, whatever the mode (skills.md)
```

### Text

```text
# wording is the binary's own; one line per event, through bootstrap::text, each on stdout
skill_created            [<repo>] skill created: <location>
skill_updated            [<repo>] skill updated: <location>
skill_removed            [<repo>] skill removed: <location>
agent_created            [<repo>] agent created: <location>
agent_updated            [<repo>] agent updated: <location>
agent_removed            [<repo>] agent removed: <location>
agent_parse_warning, agent_render_warning   [<repo>] <action> <detail>, stdout
```

An artifact a run leaves unchanged emits nothing, so a repeat of an unchanged run emits no `Skill*` or `Agent*` event;
the warnings repeat on every run.

### Log records

```text
# the WARNING log records of agents.md, Failures while projecting; live_prefixes and retract write theirs directly
written by    reconcile's calling thread, through the invocation's Diagnostics: project runs on a fan-out worker,
              which cannot borrow it, so it is handed none and writes no record
carried by    the event it goes with: each record of that table is one AgentParseWarning or AgentRenderWarning
              event, whose repo, location, and detail it names, so the Emit reconcile_loaded builds over diagnostics
              and sink for the two fan-outs writes the event's record, then hands the event to the sink
order         the record before its event, as the reference logs before it reports (agent_install.py:97-108,130-141,
              306-307); no other event comes between them
```

## Flows

### Changing the set

```text
# product:projection-reconciliation; lines abbreviated to this epic's events
add `kit` (manifest, 2 skills, 1 agent)        ws init again, nothing changed
[kit] skill created: .claude/skills/kit-a        (no Skill* or Agent* event)
[kit] skill created: .claude/skills/kit-b
[kit] skill created: .codex/skills/kit-a …
[kit] agent created: .claude/agents/kit-rev.md …

set `extension = false` on kit                  remove kit's entry
[kit] skill removed: .claude/skills/kit-a …     (no Skill* or Agent* event: kit's skills and agents stay;
[kit] agent removed: .claude/agents/kit-rev.md   ws prune, prune.md)
```
