# Error history

The session's failure history: its entries, the capture every screen records through, the notification each capture may
raise, and the history screen. `Session`, `Notices`, `Clock`, and the fixed keys are [runtime.md](./runtime.md); `safe`
is [runtime.md](./runtime.md), Domain. The failures the overview records are [collection.md](./collection.md)'s and
[workspace-screen.md](./workspace-screen.md)'s; the detail screens' are [detail-screens.md](./detail-screens.md)'s; the
agent view's are `epic:workspace-dashboard/agent-view`'s. Retention is
`decision:workspace-dashboard/overview/error-retention`. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of the `winter-dev` repository at `6c2eca0`; "TUI" is `modules/tui/`.

## Domain

```rust
// crates/core/src/dashboard/history.rs — engineering:dashboard-error-accounting, product:dashboard-error-history
/// Session.history: every failure of the session, oldest first, unbounded; nothing is persisted or exported.
pub(crate) struct History {
    entries: Vec<Entry>,
    last_notified: HashMap<Fingerprint, Duration>,   // Clock::monotonic of the fingerprint's last notification
}
/// One failure. reference: TUI error_log.py:9-35
pub(crate) struct Entry {
    pub time: OffsetDateTime,           // Clock::now_local
    pub location: String,               // the screen and action, and the target: "WorkspaceScreen.refresh(alpha/api)"
    pub repository: Option<String>,     // the repository it concerned; None for a configuration or tmux failure
    pub message: String,
    pub program: Option<String>,        // "git" for a git call
    pub subcommand: Option<String>,
    pub args: Vec<String>,
    pub cwd: Option<PathBuf>,
    pub exit: Option<i32>,              // the exit code, or minus the signal number
    pub stderr: Option<String>,
}
/// What failed. The structured fields of a call are kept whole; nothing is truncated.
pub(crate) enum Cause {
    Repo(Box<RepoError>),               // program, subcommand, args, cwd, exit, and stderr come from it
    Internal(Box<InternalError>),       // git or a listing that could not run: message only
    Config(Box<ConfigError>),
    Tmux(ProviderFailure),              // a tmux probe; a DeclarationError arrives as its failure(root)
    Other(String),                      // a caller's own message, as the agent view's init run
}
impl Cause {
    /// The notification title a screen gives a failure of this cause: Config "config error", Tmux "tmux error",
    /// every other "git error", the reference's default (TUI screens/plugin_action_mixin.py:83-102).
    pub(crate) fn title(&self) -> &'static str;
}
/// A failure as a screen hands it to the history.
pub(crate) struct Failure { pub location: String, pub repository: Option<String>, pub cause: Cause,
    pub title: &'static str }           // the notification's title: "git error", "config error", "tmux error", ...
/// (subcommand, args, cwd): every failure with no call shares (None, [], None), as in the reference
type Fingerprint = (Option<String>, Vec<String>, Option<PathBuf>);

pub(crate) const NOTIFY_TTL: Duration = Duration::from_secs(30);   // TUI error_log.py:49
pub(crate) const NOTICE_LASTS: Duration = Duration::from_secs(6);  // TUI screens/plugin_action_mixin.py:96-102

/// Records `failure`, then raises its notification unless its fingerprint notified within NOTIFY_TTL.
pub(crate) fn capture(session: &mut Session, failure: Failure);
/// Records `failure` as capture does, its fingerprint's last notification included, and raises no notification: for
/// a caller that posts its own notice for every occurrence (the agent view's failed init run, init-run.md).
pub(crate) fn record(session: &mut Session, failure: Failure);
impl History {
    pub(crate) fn entries(&self) -> &[Entry];   // oldest first
    pub(crate) fn clear(&mut self);              // entries and last_notified both emptied
}
```

## Interfaces

### Capture

```text
# reference: TUI error_log.py:51-89, TUI screens/plugin_action_mixin.py:83-102; engineering:dashboard-error-accounting
record(session, failure)
  entry: time = session.clock.now_local(); location, repository as given; message = the cause's text (Display);
         Repo(e): program, subcommand, args, cwd, exit, stderr from e; every other cause: those None or empty
  entries.push(entry): every occurrence is kept, whether or not it notifies
  with now = session.clock.monotonic() and f = the entry's fingerprint: last_notified[f] absent, or
  now - last_notified[f] > NOTIFY_TTL -> last_notified[f] = now, and the entry is due; otherwise it is not
capture(session, failure)
  record(session, failure); when the entry is due: session.notices.notify(now, Notice { severity: Error, title:
  Some(failure.title), text: safe(message) + "\nPress L for log" }, NOTICE_LASTS); otherwise no notification
clear     entries and last_notified emptied: the next failure of any fingerprint notifies; no work, generation,
          screen state, or notice already shown changes
who calls it  only the main thread: on_done, on_action, and on_key of a screen, and the init run's finish at the
          session's step 6a, which records; its tick at step 6d only notifies
          ([init-run.md](../../agent-view/spec/init-run.md)); a worker hands its
          failures back in its Outcome, and a Done that accepts drops is recorded only where its leaf says so
          (runtime.md, Outcome::dropped; agent-view.md, Load), so a discarded refresh leaves no entry
```

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: a refresh or detail load that a
newer one replaced is discarded whole, its failures included; the reference records them from the worker as they happen
(TUI screens/workspace/screen.py:156-157).

### The history screen

```text
# reference: TUI screens/error_log/screen.py:14-111; product:dashboard-error-history
ScreenKind::History, pushed by the open-log action of the workspace and detail screens; one instance per push
rows, top to bottom   header (session.title); the table; the detail of the selected row; the footer
table   a row cursor; columns Time | Where | git | Exit | Message; one row per entry, newest first
          Time     time as HH:MM:SS
          Where    location
          git      subcommand and args joined by one space; "—" when there is no subcommand
          Exit     exit as a decimal number; "—" when None
          Message  the message's first line
detail  of the selected row; message in bold, then one line per present field, each label padded as shown:
          "when:   " time as ISO 8601 to the second, local, with no offset ("2026-12-04T10:11:12")
          "where:  " location
          "repo:   " repository, when Some: a line the reference lacks, a text difference under
                   decision:functional-parity
          "cmd:    " "$ " + program + subcommand + args joined by one space, when subcommand is Some
          "cwd:    " cwd, when Some
          "exit:   " exit, when Some
          "stderr:" in bold, then stderr without its leading and trailing whitespace, when Some
        message and stderr split at line feeds, each line on a row of its own
empty   no row, and the detail reads "No errors captured in this session." dim
contents  a copy of History::entries taken when the screen is pushed and on r and c; a failure recorded while the
          screen is open shows at the next r, as in the reference; the cursor is on the newest row after each copy
the detail follows the selected row
every string from an entry is drawn through safe (engineering:dashboard-work-lifecycle)
```

Times are local, as the reference's `datetime.now()` gives them (TUI error_log.py:62, TUI
screens/error_log/screen.py:74,99): the offset is the one the binary read at start ([runtime.md](./runtime.md), Domain).

### Keys

```text
# reference: TUI screens/error_log/screen.py:23-27 (q, c, r), Textual 8.2.4 screen.py:270-273 (Tab, BackTab),
# widgets/_data_table.py:273-284 (the table, the screen's one focusable widget). No action id: the keymap binds
# nothing here (product:dashboard-keyboard-control). The one list of the keys on_key takes; takes(key) is true
# exactly for these; every other key -> None, and with no native bound here, nothing happens
q                     back: Some(Pop)
c                     clear: History::clear, then the copy is taken again: an empty table and the empty-state detail
r                     refresh: the copy is taken again
Up, Down              the row cursor one row, stopping at the ends
PageUp, PageDown      the row cursor by the table's visible height in rows, clamped
Ctrl+Home, Ctrl+End   the row cursor to the first or last row
Left, Right           scroll the table one column of cells left or right
Home, End             scroll the table fully left or right
Tab, BackTab, Enter   nothing: the table keeps focus, and a selected row opens nothing
each answers Some(Stay) unless it says otherwise
own_footer  (q, "q", "Back"), (c, "c", "Clear"), (r, "r", "Refresh"): the key, its text, its label
```
