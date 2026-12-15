---
name: terminal-handoff
external: github:paul-gross/winter#823
depends-on:
  - background-dispatch
code:
  - winter-workspace/crates/core/src/dashboard/terminal.rs::Terminal
  - winter-workspace/crates/cli/src/terminal.rs::Opened
  - winter-workspace/crates/core/src/dashboard.rs::Dashboard
  - winter-workspace/crates/core/src/programs.rs::OsPrograms
---

# Lend and reclaim the controlling terminal

Implement the terminal mode of [Interfaces](../spec.md#interfaces) and [Flows](../spec.md#flows) for
`product:selection-actions` under `decision:workspace-dashboard/terminal-stack`.

## Change

- Enable terminal-mode actions through the same admission, identity and trace path. The binary prepares the descriptors
  and transfers foreground ownership. The program adapter maps the descriptors, spawns, waits, signals and reaps.
- Pass deferred dashboard interrupts to the program wait so cancellation works while the terminal input loop is
  suspended. Restore the terminal before shutdown continues.
- Document the shared spawn boundary in the target's architecture guidance.
- Restore modes, keys, size and the complete frame on return. Recover from failure and interruption or end cleanly on
  failed re-entry.

## Acceptance

- `workspace:unit-test`: a scripted handoff preserves selection and drops pending keys; re-entry failure terminates
  instead of reading from a broken terminal. The terminal launch receives the action root's trace context, replacing the
  caller's context and removing stale `TRACESTATE` when the action root has none.
- `workspace:manual-dashboard`: extend the scratch exercise with a local fd 3 reader, redirected stdout, resize, failed
  launch, stopped child and interruption. Record that the child has the foreground when it begins and that the parent
  recovers foreground ownership, cursor, modes and usable input. Separately, after the scratch child reports readiness
  in the foreground, send SIGINT to the owned dashboard PID alone. Verify that its wait cancels and reaps the child and
  restores the terminal on shutdown. `workspace:architecture` checks the spawn boundary.
