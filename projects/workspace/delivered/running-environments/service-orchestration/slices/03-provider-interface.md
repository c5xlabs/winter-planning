---
name: provider-interface
external: github:paul-gross/winter#414
depends-on:
  - epic:running-environments/scope-environment
---

# The provider interface and its host port

Lands the seam every provider epic implements and the dispatch calls: the `services` module, the types and the
`ServiceProvider` trait of [provider-contract.md](../spec/provider-contract.md), Domain, `services/provider.rs`, and the
`ProviderHost` port of `services/host.rs` with the types it answers, `os` included. Delivers the interface half of
`engineering:service-provider-conformance` and `engineering:provider-contract`, under
`decision:builtin-service-providers`: one interface in the binary and no provider as a separate executable. The trait
takes the `LaunchEnvironment` of `epic:running-environments/scope-environment`'s consumers.md. Every item is `pub` and
re-exported, as Domain, Visibility, gives, so nothing here is unused before its first caller.

## Change

- `lib.rs` declares `services`; `services.rs` declares the `pub(crate)` submodules `provider` and `host`.
- `services/provider.rs` holds `Backend`, whose declaration order is provider order, `DeclaredScope`, `Declared`,
  `Target`, `Invocation`, `ServiceProvider` with its nine methods, `DoctorCheck`, `CheckStatus`, `ProviderFailure`,
  `StatusDocument`, `EnvStatus`, `ServiceStatus`, `State`, `Health`, `LogOptions`, `Tail`, `LogRecord`, `Closed`, and
  `LogSink`. The trait's comments state the contract of Interfaces, Invocation and Backend output that each
  implementation owes: the launch environment for every process of a scoped action, the helper environment without
  `MANAGED_NAMES`, and no backend output on the binary's stdout.
- `services/host.rs` holds `ProviderHost`, `FileId`, `ProcStat`, `Signal`, and `SignalError`; `LockGuard` is declared in
  `files.rs`, as Domain gives.
- `crates/core/Cargo.toml` gains `time` 0.3 with `formatting` and `parsing`, for `OffsetDateTime` (Domain);
  `context/architecture/structure.md`'s dependency table gains its row.
- `ServiceProvider`, `ProviderHost`, and `LogSink` are `Sync` where Domain and Threads require it, so one reference
  serves every thread.
- A test implementation of `ServiceProvider` under `#[cfg(test)]` in `services/`, which records each call with its
  `Target`, patterns, and environment and answers what the test sets, for the unit tests of the later slices.
- The in-memory `ProviderHost` of the host comment, under `#[cfg(test)]` in `services/host.rs`, for this epic's and
  every provider epic's unit tests: files in memory, a path the test marks executable answering `is_executable` true,
  and an `io::Error` the test scripts for a given path and method answered by that method on that path; `pids`,
  `cmdline`, and `stat` as the test scripts them; every `signal` call recorded, answering the result the test scripts;
  `now` and `monotonic` advanced by `sleep` alone; `os` as the test sets it.
- `lib.rs` gains one `pub use services::provider::{…}` line naming every item of `provider.rs`, `Closed` included,
  `Declared as DeclaredService` and `Invocation as ProviderInvocation` among them, since the crate root already holds
  `bootstrap::checkout::Declared` and `process::Invocation`, and one `pub use services::host::{…}` line naming
  `ProviderHost`, `FileId`, `ProcStat`, `Signal`, and `SignalError`; `LockGuard` joins the `files` line. The re-exports
  are permanent (`decision:running-environments/service-orchestration/provider-landing`).
- `context/architecture/structure.md` gains the rows of `services`, `services/provider`, and `services/host`, and what
  each may call; `changes.md` gains the rows its tables require.
- No command changes.

## Acceptance

- A unit test: `Backend` sorts `Docker`, `ProcessCompose`, `Tmux`.
- A unit test: the test implementation, as `&dyn ServiceProvider`, is called from two `std::thread::scope` threads at
  once, and each call is recorded with its arguments.
- Unit tests of the in-memory host's files: `replace` then `read` answers the bytes, `remove` of an absent path is `Ok`,
  and `list_dir` of an absent directory is empty.
- A unit test: `is_executable` of a file is false until the test marks it executable, then true.
- A unit test: `create_dir_all` of a path scripted to fail with `PermissionDenied` answers that error, and `read` of the
  same path, unscripted for `read`, does not.
- A unit test: scripted `pids` `[7, 9]`, `cmdline(7)`, and `stat(9)` answer as scripted, and an unscripted pid answers
  `None`.
- A unit test: `signal(7, Term)` scripted `NoSuchProcess` answers it, and the recorded calls are `(7, Term)` in order.
- A unit test: `now` and `monotonic` stay put across two reads and advance by exactly 1.5 s after `sleep(1.5 s)`.
- A unit test: `os` answers `macos` when the test sets it and `linux` when it sets that.
- `cargo dev gate slice` exits 0.

## Out of scope

- The OS adapter of `ProviderHost`: `os-provider-host`. The `stream_until` of the program port: `stream-until`.
- `builtin` and the service commands' `Termination` endings, which land with their first caller:
  `service-status-command`.
- Each backend's implementation, and its entry in `builtin`: `epic:running-environments/provider-docker`,
  `epic:running-environments/provider-process-compose`, and `epic:running-environments/provider-tmux`, landed as
  `decision:running-environments/service-orchestration/provider-landing` gives.
