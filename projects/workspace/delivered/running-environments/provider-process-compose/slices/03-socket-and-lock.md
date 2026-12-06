---
name: socket-and-lock
external: github:paul-gross/winter#483
depends-on:
  - provider-scaffold
  - epic:running-environments/service-orchestration
---

# The control endpoint, the scope lock, and unlocked actions

Adds `socket_path` and the scope lock of [instances.md](../spec/instances.md): Socket layout, Lock, and Exclusion, with
the `is_writable_dir` that `ProviderHost` gains, and the lock-or-warn entry of Unlocked actions of
[lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md) that `down-action` and `restart-action` call. It builds
on `ProviderHost::lock` and `LockGuard` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain. Delivers the per-scope endpoint, missing-root, and concurrent-mutation bullets of
`product:process-compose-instances`, the endpoint half of `engineering:process-compose-instance-authority`, and the
unlocked-fallback bullet of `product:process-compose-recovery`, under
`decision:running-environments/provider-process-compose/supervisor-compatibility` for the 107-byte limit and
`decision:running-environments/provider-process-compose/reference-corrections` for the workspace `.gitignore` and the
unlocked warning.

## Change

- `ProviderHost` gains `is_writable_dir`, a directory for which access(2) `W_OK` holds, and `working_dir`, the directory
  instances.md, Socket layout, gives (the OS host answers the `Context`'s working directory, the in-memory host what its
  test sets), and every implementor in the tree gains both with the trait: the operating-system host and the in-memory
  host of `epic:running-environments/service-orchestration`, which a test scripts.
- `instance::socket_path(scope, call)` answers `<state>/pc.sock` when its path is at most 107 bytes, else
  `<runtime>/winter-pc-<uid>/<h>.sock`: `<runtime>` is a non-empty `XDG_RUNTIME_DIR` of the snapshot, else the first
  writable of `TMPDIR`, `TEMP`, `TMP`, `/tmp`, `/var/tmp`, `/usr/tmp`, and `host.working_dir()`; `<h>` is the first 16
  hex digits of SHA-256 over the scope root path. No candidate is `PcFailure::Io`; neither path fitting is
  `EndpointTooLong`. The choice is recomputed on every call and recorded nowhere; this slice creates no directory.
- `instance::take_lock(scope)`: `create_dir` of `<scope root>/.winter`, then of `<state>`, one level each; `NotFound`
  from either is `MissingRoot`, so a removed root is never recreated; then `host.lock(<state>/lock)`. For the workspace
  scope it then writes `<state>/.gitignore` holding `*\n` through `host.replace` when absent; a write failure is `Io`
  naming the file.
- `instance::lock_or_unlocked(scope)`: a scope root that is a directory takes the lock and answers its guard; one that
  is not answers no guard and writes one warning naming the scope and saying the action runs without the scope lock, so
  a concurrent action on it is not excluded.
- `instance.rs` holds `PcScope` of instances.md, Domain, with `name`, `root`, `of`, `is_workspace`, `state_dir`, and
  `log_path`. `lifecycle.rs` holds `PcFailure` with its conversion to `ProviderFailure { exit: 1 }` and the variants
  this slice constructs, `MissingRoot`, `EndpointTooLong`, and `Io`; each later slice adds the variants it constructs.
  `EndpointTooLong` names both paths and the limit and says to set a shorter `XDG_RUNTIME_DIR`.
- `socket_path`, `take_lock`, and `lock_or_unlocked` have no non-test reader until an action is wired, so they are
  re-exported as `pc_socket_path`, `pc_take_lock`, and `pc_lock_or_unlocked`, with `PcScope` and `PcFailure` `pub` and
  re-exported by those names (instances.md, System, Visibility).
- `context/architecture/structure.md` gains the control socket name among the uses of `sha2`.

## Acceptance

- Unit tests of `PcScope`: `of(root, "workspace")` is the root and `is_workspace`; `of(root, "alpha")` is
  `<root>/alpha`; `state_dir` is `<scope root>/.winter/process-compose`; `log_path("api")` is `<state>/logs/api.log`.
- Unit tests over the in-memory host: a short root gives `<state>/pc.sock`; a root that makes it 108 bytes gives the
  fallback under `XDG_RUNTIME_DIR`; with `XDG_RUNTIME_DIR` empty and `TMPDIR` not writable, the next candidate is used;
  with every named candidate unwritable, the `working_dir` the test set is used, and with it unwritable too the answer
  is `Io` naming it; two roots give two fallbacks, and one root twice gives one; a runtime directory too long for either
  path is `EndpointTooLong` naming both paths and 107.
- Unit tests: a scope root that does not exist is `MissingRoot` from `take_lock` and nothing is created; an existing
  root gains `.winter/process-compose/` and the lock; the workspace scope gains `.gitignore` with `*\n`, and a feature
  scope does not; an existing `.gitignore` is not rewritten.
- Unit tests of `lock_or_unlocked`: an existing root answers a guard and writes nothing; a missing root answers none,
  writes the one warning naming the scope, and creates nothing.
- A component test over `OsFiles` in an isolated tree: a second lock of the same `<state>/lock` from another thread
  blocks until the first guard drops; locks of two scopes do not block each other.
- A component test: `is_writable_dir` is true for a directory of the tree, false for a file and for a directory with
  mode 0500.
- `cargo dev gate slice` exits 0.
