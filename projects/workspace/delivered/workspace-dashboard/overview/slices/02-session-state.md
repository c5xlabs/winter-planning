---
name: session-state
external: github:paul-gross/winter#758
depends-on:
  - terminal-port
code:
  - winter-workspace/crates/core/src/process.rs::Invocation
  - winter-workspace/crates/core/src/context.rs::Context
  - winter-workspace/crates/cli/src/main.rs::main
---

# The session's notices, clock, sanitized text, and failure history

Adds what every dashboard screen shares for the session: `Session`, `Notices`, `Notice`, `Severity`, and `Clock` of
[runtime.md](../spec/runtime.md), Domain, with `local_offset`; `safe` of its `text.rs` block; and
[error-history.md](../spec/error-history.md), Domain and Capture. Delivers the notification, retention, and session-only
bullets of `product:dashboard-error-history`, `engineering:dashboard-error-accounting`, and the sanitizer
`engineering:dashboard-work-lifecycle` requires of rendered text. Retention is
`decision:workspace-dashboard/overview/error-retention`. Nothing calls it yet; its items sit under the `dashboard`
module's temporary dead-code allowance of `terminal-port`.

## Change

- `dashboard.rs` holds `Session<'h>` with `title`, `launch`, `history`, `notices`, and `clock`; `Notices::notify` keeps
  each notice, oldest first, until `now` passes its expiry; `Clock` answers the host's `monotonic` and `now`, and
  `now_local`, `now` at the offset `main` read.
- `Invocation` and `Context` gain `local_offset`: `main.rs` reads `UtcOffset::current_local_offset()` while the process
  has one thread, UTC when that errs. `crates/cli` gains the `time` dependency with `local-offset`, with its row of
  `structure.md`.
- `dashboard/text.rs` holds `safe` as the Domain gives it.
- `dashboard/history.rs` holds `History`, `Entry`, `Cause` with `title`, `Failure`, the fingerprint, `NOTIFY_TTL`,
  `NOTICE_LASTS`, `record`, `capture`, `entries`, and `clear` as error-history.md gives them.
- `structure.md` gains the rows of `dashboard/text` and `dashboard/history`.

## Acceptance

- `workspace:unit-test`: unit tests of `safe`: ESC becomes `^[`, U+009B `\u{9b}`, DEL its escape, a tab one space; a
  line feed is kept; text with no control is answered borrowed and unchanged.
- `workspace:unit-test`: unit tests of `capture` over a `MemoryHost` clock:
  - the first failure of a fingerprint is one entry and one Error notice titled as its `Failure`, reading
    `<message>\nPress L for log`, lasting 6 s;
  - the same fingerprint again at 10 s and at exactly 30 s adds an entry each and no notice; at 31 s it notifies;
  - failures with no call share one fingerprint;
  - `record` adds an entry, raises no notice, and stamps the fingerprint, so a `capture` of it 10 s later raises none;
  - `clear` empties the entries and the stamps, and the next failure of any fingerprint notifies.
- `workspace:unit-test`: unit tests of `Entry`: a `Repo` cause carries program, subcommand, args, cwd, exit, and stderr;
  `Config`, `Tmux`, `Internal`, and `Other` carry the message alone; `time` is `now_local` at the invocation's offset.
- `workspace:unit-test`: a unit test of `Cause::title`: `Config` "config error", `Tmux` "tmux error", every other cause
  "git error".
- `workspace:unit-test`: a unit test of `Notices`: two notices of 5 s and 6 s are both open at 4 s, one at 5.5 s, none
  at 7 s.
- `workspace:slice-gate` passes.

## Out of scope

- Drawing notices over a screen: `dashboard-command`. The history screen: `history-screen`.
