# Session tracing

The dashboard's session span, its root spans, and their background export. The command span, its settings, and its
single export at the end of an invocation are
[tracing.md](../../../../delivered/parallel-workspaces/component-runtime/spec/tracing.md), which names this epic's
predecessor as the owner of what follows; the session's steps are [runtime.md](./runtime.md), The session. Reference
locations are paths under `tools/winter-cli/src/winter_cli/` of the `winter-dev` repository at `6c2eca0`; "OCT" is
`core/internal/otel_command_tracer.py`.

## Domain

```rust
// crates/core/src/trace.rs — engineering:dashboard-session-tracing. Defaults record nothing, so no other tracer
// changes.
pub trait CommandTracer: Sync {
    // ...as today, and:
    /// The command span becomes the session span: ended spans are exported in the background until the end of
    /// the invocation. Called once, by dashboard::run, before the terminal opens.
    fn session_started(&self) {}
    /// Opens a root span `name`: a new trace with no parent, a link to the session span, and the attribute
    /// winter.command = "winter dashboard". It ends when the handle drops. None when unsampled or off.
    fn root(&self, name: &'static str) -> Option<Box<dyn RootSpan + '_>> { None }
}
/// The root a worker runs under (runtime.md, Work::start): `tracer.root(name)`, else an UnrecordedRoot over `tracer`.
pub(crate) fn open_root<'t>(tracer: &'t dyn CommandTracer, name: &'static str) -> Box<dyn RootSpan + 't>;
/// Records nothing; its `tracer()` is the tracer it was opened over.
struct UnrecordedRoot<'t>(&'t dyn CommandTracer);
/// A root span, and the tracer its work runs under: through `tracer()`, `operation` opens a child of this root and
/// `child_context` answers this root's context, so the git and child-process spans of the work nest under it.
pub trait RootSpan: OperationSpan {
    fn tracer(&self) -> &dyn CommandTracer;
}
pub(crate) mod roots {   // the names, as the reference spells them (OCT:237-280 and the TUI screens)
    pub const REFRESH_WORKSPACE: &str = "dashboard refresh workspace";
    pub const REFRESH_WORKTREE: &str = "dashboard refresh worktree";
    pub const REFRESH_STANDALONE: &str = "dashboard refresh standalone";
    pub const LOAD_REPO_DETAIL: &str = "dashboard load repo detail";
    pub const LOAD_AGENT_MATRIX: &str = "dashboard load agent matrix";   // epic:workspace-dashboard/agent-view
    pub const WS_INIT: &str = "dashboard ws init";                       // epic:workspace-dashboard/agent-view
}
```

`Work::start` opens a worker's root first, on the worker's thread, and builds its `WorkerPorts` with
`tracer: root.tracer()` ([runtime.md](./runtime.md), Work); a root is never marked failed: the reference catches a
refresh's or load's failure inside its root and ends it unmarked (TUI screens/workspace/screen.py:149-181). An
unrecorded root's `tracer()` is the session's tracer, so a child process continues the session's unsampled context, as
the reference's `inject` gives it.

## Interfaces

### The binary's part

```text
# crates/cli/src/trace.rs — reference: OCT:38,140-200,237-280,349-420
session_started  only with the command span recording; starts the thread `trace-flush`; spans that end after this
                 are queued instead of waiting for the end of the invocation
root             a span with no parent, a link to the session span's context, and winter.command; its children are
                 operation spans parented on it; sampled as the session span was, so an unsampled session records
                 no root
trace-flush      every FLUSH_INTERVAL = 5 s: take the queue; empty -> no request; else one export request of the whole
                 batch, with the exporter's timeout. One thread, so flushes never overlap; ending a span only queues
                 it. A failed or timed-out flush drops its batch and writes nothing during the session; a panic on
                 the thread is caught there and ends it, later spans then going to the final batch
finish           with a session: the session span ends and is queued; trace-flush is signalled and, once any flush
                 in flight ends, sends the final batch, the session span and every root ended since the last flush,
                 then ends; finish waits for it within EXPORT_CAP (100 ms) from the signal, as tracing.md's single
                 export is bounded; at the cap it stops waiting, and a final batch not yet sent is dropped with one
                 Debug record. The exporter and its HTTP client live and drop on trace-flush alone, never on the
                 calling thread or in main
a panicked flush the final batch goes out on trace-export, tracing.md's thread, as without a session
the process      trace-flush is never joined past the cap: the binary exits with it still running
without a session  finish is tracing.md's, unchanged
```

### Architecture changes

```text
# context/architecture/structure.md of winter-workspace
threads      the binary's threads gain trace-flush, started by session_started
outlive      trace-flush joins trace-export and http-client-init as a thread the binary may exit with still running
exporter     the exporter and its HTTP client are dropped on trace-flush, or on trace-export after a panicked
             flush, never on the caller or in main
```
