---
name: hook-dispatch
external: github:paul-gross/winter#611
depends-on:
  - stream-errors-and-child-listing
  - script-preflight
  - script-invocation
  - epic:agent-ready-operation/extension-declarations
code:
  - winter-workspace/crates/core/src/termination.rs::RepoMessage
  - winter-workspace/crates/core/src/bootstrap.rs::Action
  - winter-workspace/crates/core/src/bootstrap.rs::text
---

# Run one phase's hooks across the adopted extensions

Adds `crates/core/src/hooks.rs` with `Phase`, `Scope`, and `dispatch` of
[lifecycle-hooks.md](../spec/lifecycle-hooks.md), Domain and Dispatch. It also adds `HookError` of
[invocation-contract.md](../spec/invocation-contract.md), Hooks, which `RepoMessage::Hook` carries, and the `hook_ran`
action. Builds the merged-stream read-back of Seams, with lossy decoding registered as a deviation under
`decision:reference-crashes`. Builds the hook's read failure of Execution policy, whose kill the port keeps
(`stream-errors-and-child-listing`), and the hook column of Script preflight. Delivers the hook half of the first two
bullets of `product:controlled-execution` and the hook-order, repeat-run, and sibling-failure bullet of
`product:lifecycle-contributions`, under `decision:agent-ready-operation/executable-extensions/hook-policy`. Also
delivers `engineering:hook-phase-accounting`'s rule against retries. The set and the adoption gate are
`extensions::resolve` and `adopts` of
[extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md). The
manifest is `manifest::load` of
[extension-manifest.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-manifest.md).
Nothing calls `dispatch` until the phase slices land.

## Change

- `hooks.rs` holds `Phase` (`OnEnvInit`, `OnEnvDestroy`, and `OnWorkspaceReconcile`, each named by its manifest key),
  `Scope` (`Workspace`, and `Env { name, index }`), and `dispatch` with the spec's signature: it reports through the
  caller's `Emit` and writes no log record. Under `adopt_extensions = "none"`, nothing is read and nothing starts.
  Otherwise `dispatch` resolves the set at each call and walks `set.extensions` in order, one at a time.
- Per extension, as Dispatch gives it: an absent source, or `adopts(mode, e, Hooks)` false, is skipped with no event. A
  failed manifest load is `Hook(Manifest)`. A phase value that is absent or `""` succeeds with nothing run. A preflight
  refusal from `scripts.rs` is `Hook(EscapesExtension | NotFound | NotExecutable)`, and nothing starts.
- A hook that passes preflight emits `CmdStarted` with command `hook <phase>`. It is then started with the hook row's
  call from `scripts.rs` through `stream`. `WINTER_EXT_DIR` is the extension's source in every scope, never an env
  worktree. Each line becomes a `CmdOutputLine` as it arrives, split at `\n` and decoded with invalid bytes replaced.
- `StreamError::Start` maps to `Hook(Spawn)` with no `CmdCompleted`. `StreamError::Read` maps to `Hook(Read)`; the port
  has already killed the child and there is no `CmdCompleted`. Otherwise `CmdCompleted` carries `exit.number()`. A
  non-zero number is `Hook(Exit { code })`, and zero is `RepoAction` `HookRan` at the hook's cwd with the phase name as
  detail.
- A failure is a `RepoError` for the extension's name and never stops a later extension. Nothing is retried or recorded.
  `dispatch` answers `Ok(true)` when no extension failed, and `Err` with the sink's ending when `emit` refuses an event,
  after which no later hook starts.
- `termination.rs`: `RepoMessage` gains `Hook(HookError)`. `HookError` holds the spec's seven variants, rendered as text
  so `RepoMessage` keeps `Clone` and `Eq`.
- `bootstrap.rs`: `Action` gains `HookRan`, wire name `hook_ran`, which `text` writes as `[<repo>] <detail> ran` on
  stdout.
- `lib.rs` declares `hooks` and re-exports `Phase`, `Scope`, `HookError`, and `dispatch` by name, for the component
  tests, as `context/architecture/changes.md`, A domain module, has it for an entry no command reaches yet.
  `context/architecture/structure.md` gains the row of `hooks.rs`.

## Acceptance

Component tests in an isolated tree, with real scripts through `OsPrograms` unless a fake program port is named:

- Extensions `a`, `b`, and `c`, where `b`'s `on_env_init` exits 3 and `c` declares none, give `a`'s `CmdStarted`, output
  lines, `CmdCompleted`, and `HookRan`, then `b`'s `CmdStarted`, output lines, `CmdCompleted` with returncode 3, and
  `RepoError` naming `Exit { code: 3 }`, and nothing for `c`. The answer is `Ok(false)`.
- Under `adopt_extensions = "none"`, no script runs, no event is emitted, and the answer is `Ok(true)`. An opted-out
  repository, a manifest-less standalone under `all`, and a declared extension whose source is absent each run nothing
  and emit nothing.
- A standalone extension and a project extension run in the order of `set.extensions`: standalones in merged order, then
  project extensions. The project extension's `WINTER_EXT_DIR` is `<root>/projects/<name>`, even under `Scope::Env`.
- A manifest with `[provides]` fails that extension with `Hook(Manifest)`, and the next extension's hook runs.
- A hook declared as `""` runs nothing and counts as success. Declared paths that escape, are missing, or are not
  executable each give their `HookError`, with no `CmdStarted`.
- A script whose stderr and stdout lines alternate gives `CmdOutputLine`s in the order written. A line holding the byte
  `0xff` arrives with `U+FFFD` in its place, and the hook's result is its exit code.
- A script killed by signal 9 gives `CmdCompleted` returncode -9 and `Exit { code: -9 }`.
- With a fake program port, `StreamError::Start` gives `Hook(Spawn)` and `StreamError::Read` gives `Hook(Read)`. Neither
  emits `CmdCompleted`, and the next extension still runs.
- Two dispatches start each hook twice, and a failing hook is started once per dispatch. A manifest written between the
  two dispatches is used by the second.
- An `emit` that refuses the first `CmdOutputLine` ends `dispatch` with its ending once the running hook has ended, and
  the next extension's hook does not start.
- A unit test of `text`: `HookRan` for repo `a`, detail `on_env_init`, writes `[a] on_env_init ran` to stdout. Its JSON
  event has action `hook_ran`.
- `cargo dev gate slice` exits 0.

## Out of scope

- Where each phase runs and what its result does to the target: `workspace-hook-phase`, `env-init-hook-phase`,
  `env-destroy-hook-phase`, and `strict-destroy-hook`.
