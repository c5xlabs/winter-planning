---
name: stream-until
external: github:paul-gross/winter#416
depends-on:
  - os-provider-host
  - epic:running-environments/scope-environment
code:
  - winter-workspace/crates/core/src/programs.rs::RunPrograms
  - winter-workspace/crates/core/src/programs.rs::OsPrograms
---

# A streamed program that ends on request

Adds `Ended` and `RunPrograms::stream_until` of [provider-contract.md](../spec/provider-contract.md), Program port: as
`stream`, stderr joined to stdout and each line handed over as it arrives, with a `stop` check after each line and at
most 100 ms apart while none arrives; once `stop` answers true the child, or its group under `Group::Own`, gets
`SIGKILL`, is reaped, and the call answers `Stopped`. It honours `Call.group` and `Call.interrupts` of
`epic:running-environments/scope-environment`'s value-lookups.md as `run` does. Delivers the follower half of
`engineering:service-stream-lifecycle`: a follower a provider starts is ended and reaped on request, and no managed
workload is signalled. Every provider epic's log followers use it.

## Change

- `programs.rs` gains `Ended`, `Exit` of a child that ended by itself or `Stopped`, and `stream_until` on `RunPrograms`,
  whose default body returns an `Unsupported` error, as `stream`'s does.
- `OsPrograms` implements it on the shared pipe that `stream` uses, without a reader thread; `Err` only when the program
  cannot be started.
- `Ended` is re-exported on the `programs` line of `lib.rs`.

## Acceptance

- Component tests in `crates/core/tests/programs.rs`: a child printing three lines and exiting 0 answers `Exit` with
  code 0 after the three lines, in order; a final line without a newline is handed over too.
- A component test: a silent `sleep 60` child under a `stop` that turns true after 300 ms answers `Stopped` within 500
  ms, and the child is reaped.
- A component test, under testing.md's exception that `os-provider-host` adds, which this slice extends to
  `stream_until`'s stop kill: a `Group::Own` shell child that starts `sleep 60 > fifo &` and waits, stopped by `stop`,
  leaves no writer of the test's FIFO, which then reads end of file.
- A component test: `stop` is called at least once per 100 ms while the child is silent, as a counter shows.
- A unit test: a port that does not override `stream_until` answers `Unsupported`.
- `cargo dev gate slice` exits 0.
