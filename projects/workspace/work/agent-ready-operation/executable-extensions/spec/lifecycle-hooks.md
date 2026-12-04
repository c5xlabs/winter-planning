# Lifecycle hooks

The three hook steps and their dispatch: where each runs inside the delivered commands, which extensions it starts, the
events it reports, and how its result reaches the target and the exit code. What a hook is given and what is read back
is the [invocation contract](./invocation-contract.md), Seams, Script preflight, and Hooks; the set and `adopts` are
[extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md); the hook
values are the `hooks` of
[extension-manifest.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-manifest.md).
The steps are those that
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md),
[init.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/init.md), and
[destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md) assign to this epic; their
run order, `InitEvent`, and exit rules hold unchanged. The workspace hook is this epic's by init.md's Steps table, which
overtakes reconciliation.md's row giving "hooks" to `epic:agent-ready-operation/extension-management`. Reference
locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## System

```text
bootstrap::reconcile                       bare `ws init`, and the workspace part of `ws init --all`
  1-3 as reconciliation.md, Running `ws init`, with the steps other epics add inside 3, once they land
  3a. hooks::dispatch(OnWorkspaceReconcile, Scope::Workspace)       after step 3's standalone target, whatever its
                                                                    last step is; not when the run ended Stopped
  4   agents_md::refresh, as reconciliation.md
      # the reference runs the hook last, after its standalone target; it has no refresh step
      # (modules/workspace/init_service.py:348-358), so the hook's place before 4 is this binary's
env_create::reconcile_env(name)            `ws init <env>`, and each env of `ws init --all`
  a-f as init.md, reconcile_env
  g.  hooks::dispatch(OnEnvInit, Scope::Env { name, index })        index: step a's; whatever d or f reported; not
                                                                    after a or b fail
env_destroy, per target                    `ws destroy`
  1-8 as destroy.md, Per target
  9.  hooks::dispatch(OnEnvDestroy, Scope::Env { name, index })     index: `lookup(name)` over the registry the run
                                                                    already read; not on --dry-run (destroy.md, 5)
# reference: modules/workspace/init_service.py:249-296,338-365; modules/workspace/destroy_service.py:261-268,384-401
```

`ws init <env>` alone runs no workspace hook, and the workspace hook runs once per invocation: `--all` runs it in its
workspace part, before `discover`, and never per env (`product:lifecycle-contributions`).

## Domain

```rust
// crates/core/src/hooks.rs — product:lifecycle-contributions, engineering:hook-phase-accounting
pub enum Phase { OnEnvInit, OnEnvDestroy, OnWorkspaceReconcile }   // the manifest key, its name in events
pub enum Scope<'a> { Workspace, Env { name: &'a str, index: i64 } }   // index: the caller's, below

// Ok(true) when no extension failed, also when nothing ran; Err(the sink's ending) when the sink cannot write: no later
// hook starts, and a running one is waited for, as reconciliation.md, Fan-out, gives a stopped run
// emit: bootstrap's Emit, which the caller builds over the invocation's diagnostics and sink, as extension-set.md,
// Domain, gives a step that writes no log record; dispatch writes none. Re-exported from lib.rs for its component
// tests, as context/architecture/changes.md, A domain module, has it for an entry no command reaches yet
pub fn dispatch(ports: &Ports<'_>, env: &ProcessEnv, workspace: &Workspace, phase: Phase, scope: Scope<'_>,
    emit: &mut Emit<'_>) -> Result<bool, Termination>;

// crates/core/src/termination.rs — RepoMessage gains
Hook(HookError),                          // HookError of the invocation contract, Hooks; repo: the extension's name

// crates/core/src/bootstrap.rs — Action gains
HookRan,                                  // "hook_ran"   location: the hook's cwd, detail the phase name
```

`hook_ran` is written `[<repo>] <detail> ran` on stdout through `bootstrap::text`, one line per event, in the binary's
own wording (reference: `modules/workspace/init_reporter.py:94-95`).

## Interfaces

### Dispatch

```text
# reference: modules/workspace/extension_hook_service.py:116-256
dispatch(phase, scope)
  adopt_extensions = "none"   -> nothing is read or started, no event; true
  set := extensions::resolve(workspace)                        # extension-set.md; at this step, not earlier
  cwd := <root> for Scope::Workspace; <root>/<name> for Scope::Env
  per e of set.extensions, in order, one at a time; a failure never stops a later extension:
    e's source absent, or not adopts(mode, e, Hooks)   -> skipped, no event
    manifest::load(e) Err                              -> RepoError repo e.name, Hook(Manifest); failed
    the phase's value absent or ""                     -> nothing; succeeded
    preflight (invocation contract, Script preflight)  -> RepoError repo e.name, Hook(EscapesExtension | NotFound |
                                                           NotExecutable); failed; not started
    CmdStarted repo e.name, command "hook <phase>"
    start: the Hook row of the invocation contract, Seams, through the program port's `stream`
            a start error                                    -> RepoError repo e.name, Hook(Spawn); failed; no CmdCompleted
    CmdOutputLine repo e.name per line, as it arrives
      a read error after the start                     -> the child is killed as the program port's `stream` kills it
                                                          (invocation contract, Execution policy, process tree);
                                                          RepoError repo e.name, Hook(Read); failed; no CmdCompleted
    CmdCompleted repo e.name, command "hook <phase>", returncode exit.number()
    exit.number() != 0                                 -> RepoError repo e.name, Hook(Exit { code: exit.number() });
                                                          failed
    else                                               -> RepoAction repo e.name, location cwd, HookRan, detail phase
  Ok(true) when no extension failed
```

```text
# decision:agent-ready-operation/executable-extensions/hook-policy, engineering:hook-phase-accounting
order       set.extensions: the standalones not opted out in merged order, then the project extensions
            (extension-set.md); no ordering is derived from `requires` or names
sources     WINTER_EXT_DIR is e's source in every scope: a standalone's clone, or a project extension's source
            checkout <root>/projects/<name>, never the env's worktree of it
repeat      a hook starts once per dispatch and is never retried; every run starts it again, and HookRan repeats
            (Domain, above); nothing records that a hook ran
index       Scope::Env's index is WINTER_ENV_INDEX, as the caller supplies it: reconcile_env's from step a, which
            recorded it; ws destroy's from `lookup(name)` of lock-and-state.md, Env index allocation, over the
            registry it already read (reference: modules/workspace/env_index.py:129-152): destroy.md's `destroy`
            gains `env_index: i64`, which `run` computes per selected name over the registry of its Selection,
            step 4, since `destroy` itself reads no registry
lock-and-state.md = ../../../../delivered/parallel-workspaces/workspace-configuration/spec/lock-and-state.md
```

### Results

| Step                         | `dispatch` Ok(false)                                                                                                                                   |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 3a of `bootstrap::reconcile` | Its RepoError events end the run with exit 1, under reconciliation.md's exit rule; no target is completed for it, as the hook runs after `standalone/` |
| g of `reconcile_env`         | The env's target completes with success false (init.md, reconcile_env)                                                                                 |
| 9 of `ws destroy`            | destroy.md, Per target, step 9: `StrictAbort(Hook)` and stop with `--strict`; else remembered, and the target fails at the end                         |

A hook's failure is reported beside the structural and provisioning results of its target; nothing else is skipped for
it, and no hook is skipped for an earlier failure (`engineering:hook-phase-accounting`).

## Flows

### A failing hook among three

```text
ws init feat, extensions a, b, c; b's on_env_init exits 3; c declares none
  → feat
  … the worktree events of init.md …
  [a] $ hook on_env_init
  [a] <a's lines>
  [a] on_env_init ran
  [b] $ hook on_env_init
  [b] <b's lines>
  stderr [b] ✗ hook on_env_init (exit 3)
  stderr [b] ERROR: hook on_env_init exited with code 3
  stderr ✗ feat failed
  exit 1
```
