---
name: root-spans
external: github:paul-gross/winter#759
depends-on:
  - terminal-port
code:
  - winter-workspace/crates/core/src/trace.rs::CommandTracer
---

# Root spans in the tracer seam

Adds the library side of the dashboard's root spans: `session_started`, `root`, `open_root`, `UnrecordedRoot`,
`RootSpan`, and the `roots` names of [session-tracing.md](../spec/session-tracing.md), Domain. Part of
`engineering:dashboard-session-tracing`. Every tracer keeps the defaults, so nothing records a root yet.

## Change

- `CommandTracer` gains `session_started`, doing nothing by default, and `root`, answering `None` by default.
- `trace.rs` gains `RootSpan`, `open_root`, which answers `tracer.root(name)` or an `UnrecordedRoot` over `tracer`, and
  the `roots` module with the six names.
- `NoTrace` and the binary's `Tracer` are unchanged.
- `open_root`, `UnrecordedRoot`, and `roots` carry the dashboard's temporary dead-code allowance of `terminal-port`,
  named in its `rust.md` paragraph, until `screens-and-work` and the screens call them; `dashboard-command` narrows it.

## Acceptance

- `workspace:unit-test`: unit tests: `open_root` over `NoTrace` answers a root whose `tracer()` is that `NoTrace`, and
  an operation opened through it is one `NoTrace` opens; over a test tracer whose `root` answers a span, `open_root`
  answers that span.
- `workspace:slice-gate` passes.

## Out of scope

- Recording, linking, and exporting roots: `session-export`.
