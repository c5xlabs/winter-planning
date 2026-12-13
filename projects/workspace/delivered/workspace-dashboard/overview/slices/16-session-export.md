---
name: session-export
external: github:paul-gross/winter#772
depends-on:
  - root-spans
  - dashboard-command
code:
  - winter-workspace/crates/cli/src/trace.rs::Tracer
---

# The session span and its background export

Adds the binary's part of the dashboard's tracing: [session-tracing.md](../spec/session-tracing.md), The binary's part
and Architecture changes, with the `rust.md` row of [runtime.md](../spec/runtime.md), Architecture changes, for the
`trace-flush` thread's caught panic. Delivers `engineering:dashboard-session-tracing`: the command span as the session
span, each root in a new trace linked to it, the export every 5 s, and the 100 ms bound at quit.

## Change

- `Tracer` implements `session_started`, which starts `trace-flush` when the command span records, and `root`, a span
  with no parent, a link to the session span, and `winter.command`, sampled as the session span was.
- `trace-flush` takes the queue every 5 s and sends it as one request, none when empty; a failed flush drops its batch
  and writes nothing; a panic on it is caught there and ends it.
- `finish` with a session ends the session span, signals `trace-flush`, and waits for the final batch within
  `EXPORT_CAP`; at the cap it stops waiting and a batch not yet sent is dropped with one Debug record. After a panicked
  flush the final batch goes out on `trace-export`. The exporter and its HTTP client drop on `trace-flush`, or on
  `trace-export` after a panicked flush.
- `structure.md`: `trace-flush` among the binary's threads and those it may exit with still running; where the exporter
  drops. `rust.md`, Errors: `trace-flush`'s caught panic beside the three tracer panics.
- `ScriptedTerminal` (`terminal-port`) gains a scripted step that holds the next event until a condition the test gives
  holds, checked between waits, so a script can wait for work running on worker threads.

## Acceptance

- `workspace:executable-test`, which runs the unit tests of `crates/cli`: unit tests in `crates/cli/src/trace.rs`,
  through `Tracer::with_exporter` with an exporter of the test's own that records what it is handed, and no socket:
  - with the command span recording, `session_started` starts `trace-flush`; with tracing off or unsampled, no thread
    starts and `root` answers `None`;
  - a root has no parent, a new trace id, one link to the session span's context, and `winter.command`
    `winter dashboard`; an operation opened through its `tracer()` is its child;
  - roots ended after `session_started` are handed to the exporter on `trace-flush` within 5 s plus the test's margin,
    in one request, and no request is made for an empty queue;
  - an exporter that answers an error for one flush: that batch is not sent again by the next flush or the final batch,
    and nothing is written to stderr;
  - `finish` hands one final batch holding the session span and every root not yet flushed;
  - an exporter that does not return until the test releases it: `finish` returns within 100 ms of its signal, and the
    unsent batch is dropped with one Debug record; the test releases the exporter after its assertions;
  - an exporter that panics in a flush: `finish` sends the final batch on `trace-export`;
  - the exporter is dropped on `trace-flush`, never on the thread that called `finish`.
- `workspace:unit-test`: a unit test of `dashboard::run` over a `ScriptedTerminal` with a recording tracer: opening the
  dashboard and pressing r three times before the first poll, the script holding each next r, by that step, until the
  recording tracer has ended the previous refresh's root, opens four roots named `dashboard refresh workspace`, each on
  a worker thread, and the git calls of each refresh open their spans through that root's tracer.
- `workspace:architecture` passes with the new rows.
- `workspace:slice-gate` passes.
