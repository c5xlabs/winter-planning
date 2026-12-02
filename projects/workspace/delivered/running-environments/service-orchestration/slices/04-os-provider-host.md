---
name: os-provider-host
external: github:paul-gross/winter#415
depends-on:
  - provider-interface
code:
  - winter-workspace/crates/core/src/files.rs::OsFiles
  - winter-workspace/crates/core/src/programs.rs::OsPrograms
  - winter-workspace/crates/core/src/context.rs::Context
  - winter-workspace/crates/core/src/process.rs::run_with
---

# The operating system's provider host, in every command's context

Adds the OS adapter of `ProviderHost` of [provider-contract.md](../spec/provider-contract.md), Domain, split as the host
comment places it: the file half, every path method and the `/proc` reads of `pids`, `cmdline`, and `stat`, in
`files.rs`, the one library file that names `std::fs`; the system half, `is_executable` by `access(2)`, `uid`, `signal`
by `kill(2)`, `now`, `monotonic`, `sleep`, and `os`, in `programs.rs`, the one library file that names `rustix`,
`Instant::now`, and `thread::sleep` and reads a clock. Per Provider set, `Context` gains `host`, which `run` builds
beside the files and programs, so a command builds `DispatchPorts` from its `Context` and names no OS adapter itself.
Serves `engineering:composition-root` and `engineering:domain-io-boundaries`; the methods are those every provider
epic's spec calls through `call.host`.

## Change

- The adapter answers each method of `ProviderHost` as Domain comments it: `replace` writes `<name>.tmp` beside the path
  and renames it; `create_dir` treats `AlreadyExists` as `Ok`; `remove` and `remove_dir_all` treat `NotFound` as `Ok`;
  `list_dir` of a missing directory is empty; `lock` opens the file for append and blocks on an exclusive lock, and
  dropping the `LockGuard` releases it; `pids` lists the numeric entries of `/proc`, empty when unreadable; `cmdline`
  splits `/proc/<pid>/cmdline` at NUL; `stat` reads `/proc/<pid>/stat` after the last `)`; `signal` sends `kill(2)`,
  signal 0 for `Probe`; `os` answers `std::env::consts::OS`.
- `crates/core/Cargo.toml`'s `rustix` gains the `fs` feature for `access(2)`; its row in
  `context/architecture/structure.md` names the host's calls.
- `context/standards/rust.md`, the clock paragraph, says `programs.rs` also reads the wall clock and sleeps for the
  provider host, which a provider takes through `call.host` and never reads itself; `structure.md`'s rows of `files.rs`
  and `programs.rs` name their half of the adapter.
- `Context` gains `host: &dyn ProviderHost`; `run_with` builds the adapter once per invocation. `changes.md`, A command,
  names `cx.host` as the host a command hands the services module.
- The adapter is re-exported by name from `lib.rs` for the component tests, on the `files` line.
- `context/standards/testing.md`, What a test never does, gains a named exception, which provider-contract.md's host
  section records: an OS-host or program-port component test may signal, and read `/proc/<pid>/stat` of, only a child it
  started itself inside its tree, and kills that child on cleanup, an unwind included; it may list `/proc`, read only,
  and read the `cmdline` of the test process and of that child, and nothing else under `/proc`; a child's descendants
  are witnessed by a FIFO the test holds open for reading, which reads end of file once every writer is gone.

## Acceptance

- Component tests in `crates/core/tests/provider_host.rs` over the isolated tree: `replace` leaves the new bytes and no
  `.tmp` file; `create_dir_all` with mode `0o700` creates a directory of that mode; `is_executable` is true for a
  `0o755` file and false for a `0o644` one; `file_id` changes `len` after an append and is `None` for a missing path;
  `read_from` at an offset answers at most `max` bytes from it.
- A component test: while one thread holds `lock` of a file, a second `lock` of it from another thread returns only
  after the first guard drops.
- Component tests of the process half, under the testing.md exception, each over a child the test started in its tree
  and kills on cleanup: `pids` holds the test's own process id and the child's; `cmdline` of the test's own pid holds
  the test binary's path first; `stat` of a child started with its own group answers that group as `pgrp`; `signal` with
  `Term` ends the live child, and then with `Probe`, once the child is reaped, is `NoSuchProcess`; `uid` answers the
  test's uid.
- Unit tests: `monotonic` does not decrease across two reads; `sleep(10 ms)` advances it by at least 10 ms; `os` answers
  `std::env::consts::OS`.
- The architecture test passes: no source but `files.rs` names `std::fs`, and none but `programs.rs` names `rustix`,
  `Instant::now`, or `thread::sleep`.
- `cargo dev gate slice` exits 0.
