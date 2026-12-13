# Runtime

What surrounds every dashboard screen: the `dashboard` command, the terminal port and its binary implementation, the
event loop, the screen stack, worker threads and generations, the clock, quitting, and rendered text. Screens are
[workspace-screen.md](./workspace-screen.md), [detail-screens.md](./detail-screens.md), and
[error-history.md](./error-history.md); what a refresh reads is [collection.md](./collection.md); session spans are
[session-tracing.md](./session-tracing.md). The keymap replaces [Key dispatch](#key-dispatch) with its own
(`epic:workspace-dashboard/keymap`). The library and binary rules are `context/standards/rust.md` and
`context/architecture/structure.md` of `winter-workspace`; runtime.md is
[runtime.md](../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md); command-surface.md is
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md). The stack is
`decision:workspace-dashboard/terminal-stack`. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of
the `winter-dev` repository at `6c2eca0`; "TUI" is `modules/tui/`.

## System

```text
# decision:workspace-dashboard/terminal-stack, engineering:dashboard-work-lifecycle
crates/core/src/commands/dashboard.rs   the command file: Registration::Command, no options (command-surface.md,
                                        the dashboard row); run builds the session and calls dashboard::run
crates/core/src/dashboard.rs            run: the event loop, the screen stack, quitting; the Screen trait
crates/core/src/dashboard/terminal.rs   the Terminal and OpenTerminal ports, Key, TerminalEvent, and PortBackend,
                                        the ratatui Backend over a Terminal
crates/core/src/dashboard/work.rs       Work: scoped worker threads, the stop flag, generations, Done
crates/core/src/dashboard/keys.rs       KeyDispatch; DefaultKeys, the default key of each action, until the
                                        keymap's Keymap replaces it
crates/core/src/dashboard/text.rs       safe: the one sanitizer of rendered repository text
crates/core/src/dashboard/collect.rs    collection.md
crates/core/src/dashboard/workspace.rs  workspace-screen.md
crates/core/src/dashboard/detail.rs     detail-screens.md
crates/core/src/dashboard/history.rs    error-history.md
crates/cli/src/terminal.rs              TtyTerminal: OpenTerminal over /dev/tty with crossterm
```

Dependencies, each declared only by the package whose source names it, with a row of the dependency table of
`structure.md`:

| Package                 | Dependency                                           | Used by                                                  |
| ----------------------- | ---------------------------------------------------- | -------------------------------------------------------- |
| `winter-workspace-core` | `ratatui-core` 0.1                                   | `dashboard/terminal.rs` (Backend, Buffer, Cell), screens |
| `winter-workspace-core` | `ratatui-widgets` 0.3                                | the screens' tables, paragraphs, tabs, and scrollbars    |
| `winter-workspace`      | `ratatui-core` 0.1                                   | `src/terminal.rs`: Cell, Size, and the Backend trait     |
| `winter-workspace`      | `ratatui-crossterm` 0.1, which brings crossterm 0.29 | `src/terminal.rs`: CrosstermBackend over /dev/tty        |
| `winter-workspace`      | `crossterm` 0.29, with `use-dev-tty`                 | `src/terminal.rs`: raw mode, alternate screen, events    |

The library names no crossterm type and starts no asynchronous runtime. `ratatui-core`'s `TestBackend` serves the
library's screen tests.

## Domain

```rust
// crates/core/src/dashboard/terminal.rs — decision:workspace-dashboard/terminal-stack
// The binary's port. The library draws through PortBackend and reads input here; it never touches the process.
pub trait Terminal {
    fn size(&self) -> io::Result<Size>;                                     // ratatui_core::layout::Size
    fn draw(&mut self, cells: &[(u16, u16, Cell)]) -> io::Result<()>;      // ratatui_core::buffer::Cell
    fn clear(&mut self) -> io::Result<()>;
    fn set_cursor_visible(&mut self, visible: bool) -> io::Result<()>;
    fn flush(&mut self) -> io::Result<()>;
    /// The next event, waiting at most `timeout`; Ok(None) when none arrived.
    fn next_event(&mut self, timeout: Duration) -> io::Result<Option<TerminalEvent>>;
}
/// Entering raw mode and the alternate screen; dropping the Box leaves both, restoring the terminal as it was.
pub trait OpenTerminal: Sync {
    fn open(&self) -> Result<Box<dyn Terminal + '_>, OpenError>;
}
pub enum OpenError { NoTerminal, Io(io::Error) }
pub enum TerminalEvent { Key(Key), Resize }
#[derive(Clone, Copy, PartialEq, Eq, Hash)]                                 // Key, KeyCode, and Modifiers alike
pub struct Key { pub code: KeyCode, pub modifiers: Modifiers }
pub enum KeyCode { Char(char), Enter, Tab, BackTab, Esc, Backspace, Delete, Insert, Up, Down, Left, Right, Home, End,
                   PageUp, PageDown, F(u8) }
pub struct Modifiers { pub ctrl: bool, pub alt: bool, pub shift: bool }    // shift on Char is folded into the char
/// ratatui's Backend over a Terminal: draw collects the diff ratatui hands it into one `cells` slice.
pub(crate) struct PortBackend<'t> { terminal: &'t mut dyn Terminal }

// process::Invocation and Context gain `terminal: &'a dyn OpenTerminal`; main.rs passes TtyTerminal;
// crates/core/tests/support/in_process.rs passes one that answers OpenError::NoTerminal, so every screen and loop
// test is a unit test over a ScriptedTerminal, built in core's test configuration as MemoryHost (services/host.rs)
// is: its size is fixed, its events are a script of (Key or Resize, after: Duration), each next_event advances the
// MemoryHost's clock it shares by the time it waits, so a test drives polls and countdowns, and a test reads its
// frames as ratatui Buffers.
```

```rust
// crates/core/src/process.rs — rust.md, Errors. Invocation and Context gain `panics: &'a dyn HoldPanics`; main.rs
// passes its panic hook's; an in-memory invocation passes one that keeps the reports for the test to read.
pub trait HoldPanics: Sync {
    /// From now until `release`, the hook writes no report of a panic on a thread it has not armed: it keeps each
    /// report, in the order raised. Called at step 4, before the terminal opens.
    fn hold(&self);
    /// Writes each kept report to stderr, in order, and ends the hold. Called at step 8, after the terminal is
    /// restored.
    fn release(&self);
}
```

```rust
// crates/core/src/dashboard.rs
pub(crate) trait Screen {
    /// The instance id drawn when the screen was built (Work, Ticket); never SESSION.
    fn id(&self) -> u64;
    fn kind(&self) -> ScreenKind;
    fn render(&mut self, frame: &mut Frame<'_>, session: &Session);
    fn on_action(&mut self, action: ActionId, session: &mut Session, work: &mut Work<'_, '_>) -> Transition;
    /// A key no binding consumed: the screen's own keys (its navigation and fixed keys). None when the screen does
    /// not take it, so the dispatch's native binding of that key, if any, runs instead.
    fn on_key(&mut self, key: Key, session: &mut Session, work: &mut Work<'_, '_>) -> Option<Transition>;
    /// Whether on_key takes `key` in the screen's present focus, without taking it: the footer hides a native whose
    /// key the screen takes (Key dispatch, footer).
    fn takes(&self, key: Key) -> bool;
    /// Whether on_action does something with `action` on this screen; the footer shows no native of an action it
    /// does not handle, so an action whose screen or work has not landed yet is neither run nor shown.
    fn handles(&self, action: ActionId) -> bool;
    /// A finished piece of work this screen started; stale generations never arrive here (Work, below).
    fn on_done(&mut self, done: Done, session: &mut Session, work: &mut Work<'_, '_>) -> Transition;
    /// Called once per loop turn with the session clock, for polls, countdowns, and spinners.
    fn on_tick(&mut self, now: Duration, session: &mut Session, work: &mut Work<'_, '_>) -> Transition;
    /// The screen's own fixed keys for the footer, as (key, key text, label), in footer order; the keymap's natives
    /// follow them (Key dispatch, footer).
    fn own_footer(&self) -> Vec<(Key, String, &'static str)>;
}
#[derive(Clone, Copy, PartialEq, Eq, Hash)]
pub(crate) enum ScreenKind { Workspace, Worktree, Standalone, History, Agents }
pub(crate) enum Transition { Stay, Push(Box<dyn Screen>), Pop, Quit }

/// What every screen shares for the session.
pub(crate) struct Session<'h> {
    pub title: String,              // "Winter Dashboard", then " — <source override>" when the root option is set
    pub launch: Workspace,          // the configuration loaded at step 3: the overview's first last-good
    pub history: History,           // error-history.md
    pub notices: Notices,
    pub clock: Clock<'h>,
}
/// Notifications, the reference's toasts: drawn over the top screen's bottom-right corner, newest lowest, each
/// until `now` passes its expiry; a key never dismisses one. reference: Textual App.notify, default 5 s
pub(crate) struct Notices { /* (expiry, Notice), oldest first */ }
pub(crate) struct Notice { pub severity: Severity, pub title: Option<String>, pub text: String }
pub(crate) enum Severity { Information, Warning, Error }
impl Notices {
    pub(crate) fn notify(&mut self, now: Duration, notice: Notice, lasts: Duration);
}
/// monotonic() and now() of the host, and now_local(): now() at the offset main read; nothing else reads time.
pub(crate) struct Clock<'h> { host: &'h dyn ProviderHost, offset: UtcOffset }
// process::Invocation and Context gain `local_offset: time::UtcOffset`: main.rs reads it with
// UtcOffset::current_local_offset() while the process has one thread, UTC when that errs; an in-memory invocation
// sets its own. The `time` crate cannot read the offset soundly once threads run.
```

```rust
// crates/core/src/dashboard/work.rs — engineering:dashboard-work-lifecycle, reference-corrections (newest wins)
/// The screen instance and generation a piece of work belongs to. Each screen instance draws a fresh u64 id when it
/// is built; each start of a kind of work on it takes the next generation of that kind.
pub(crate) struct Ticket { pub screen: u64, pub kind: WorkKind, pub generation: u64 }   // Copy, Eq, Hash
pub(crate) enum WorkKind { Refresh, Detail, Matrix, Init }
pub(crate) struct Done { pub ticket: Ticket, pub outcome: Outcome, pub diagnostics: Vec<u8> }
/// One variant per result: Overview and Standalone (collection.md), Environment and RepoDetail
/// (detail-screens.md), Matrix and Init (epic:workspace-dashboard/agent-view).
pub(crate) enum Outcome { /* each leaf adds its own */ }
impl Outcome {
    /// What a Done that accepts drops still leaves in the session: nothing, but where a leaf says otherwise
    /// (agent-view.md, Load).
    pub(crate) fn dropped(self, session: &mut Session);
}
pub(crate) struct Work<'scope, 'env> {
    scope: &'scope thread::Scope<'scope, 'env>,
    done: mpsc::Sender<Done>,
    stop: &'env AtomicBool,                 // set at quit
    ports: WorkerPorts<'env>,               // Context's read ports, cwd, and env; each worker's copy takes its own
                                            // tracer and cancelled
    pending: HashMap<(u64, WorkKind), Box<dyn FnOnce(&mut Work) + 'scope>>,  // a start waiting for a drain (Work)
    latest: HashMap<(u64, WorkKind), (u64, Arc<AtomicBool>)>,  // newest generation and its cancel flag
    sent: HashSet<Ticket>,                  // tickets whose Done has arrived, cleared as their handle is joined
    workers: Vec<(Ticket, ScopedJoinHandle<'scope, ()>)>,  // every worker not yet joined, superseded ones included
}
impl Work<'_, '_> {
    /// Starts `task` on a scoped thread with the next generation, records it as the latest, and sets the cancel
    /// flag of the generation it supersedes. On that thread: open_root(cx.tracer, root) (session-tracing.md), the
    /// WorkerPorts with `tracer: root.tracer()`, the task, the root ended, then the Done sent.
    pub(crate) fn start(&mut self, screen: u64, kind: WorkKind, root: &'static str,
        task: impl FnOnce(&WorkerPorts<'_>, &mut Diagnostics<'_>) -> Outcome + Send + 'scope);
    /// Whether the latest work of (screen, kind) has not yet sent its Done.
    pub(crate) fn running(&self, screen: u64, kind: WorkKind) -> bool;
    /// True when `ticket` is still the latest of its screen and kind, and that screen is on the stack.
    pub(crate) fn accepts(&self, ticket: &Ticket, stack: &[Box<dyn Screen>]) -> bool;
}
/// The ports a worker reaches: those of Context, which are Sync. Its Diagnostics, handed beside them, is over a
/// buffer of its own with `log`.
pub(crate) struct WorkerPorts<'p> { pub files: &'p dyn ReadFiles, pub programs: &'p dyn RunPrograms,
    pub tracer: &'p dyn CommandTracer, pub host: &'p dyn ProviderHost,
    pub cancelled: &'p dyn Fn() -> bool,    // stop, or this generation's cancel flag
    pub start: &'p Path,                    // the invocation's cwd, where every load discovers the workspace root
    pub env: &'p ProcessEnv,                // the snapshot: PATH and the tmux server's environment (collection.md)
    pub log: Log }
/// Screen id 0, SESSION, is no screen's: work started under it belongs to the session. Its one kind is Init, which
/// epic:workspace-dashboard/agent-view adds with MutatingPorts, Work::start_mutating, Session.init, and the loop
/// hooks below ([init-run.md](../../agent-view/spec/init-run.md), Runtime seams).
pub(crate) const SESSION: u64 = 0;
```

```rust
// crates/core/src/dashboard/keys.rs — product:dashboard-layout-navigation. The one declaration of the dispatch
// seam; the keymap's Keymap implements it (dispatch.md).
pub(crate) struct ActionId(pub &'static str);       // "workspace.refresh", the names of keymap's Action registry
pub(crate) enum Fed {
    Action(ActionId),
    /// A key no sequence or single binding consumed, with the action natively bound to it on that screen, if any.
    Key { key: Key, native: Option<ActionId> },
}
pub(crate) trait KeyDispatch {
    /// Feeds one key at `now`; answers what it completes, in order.
    fn feed(&mut self, screen: ScreenKind, key: Key, now: Duration) -> Vec<Fed>;
    /// Called at step 5 and on every Push with the opened screen's kind; DefaultKeys reports nothing.
    fn opened(&mut self, screen: ScreenKind, now: Duration, notices: &mut Notices);
    /// The instant a held sequence fires on its own (keymap's timeout); None when nothing is held.
    fn deadline(&self) -> Option<Duration>;
    fn fire_due(&mut self, screen: ScreenKind, now: Duration) -> Vec<ActionId>;
    /// The footer's natives of `screen`, in footer order.
    fn natives(&self, screen: ScreenKind) -> Vec<Native>;
    /// The action natively bound to `key` on `screen`, read without feeding (step g, after a transition).
    fn native(&self, screen: ScreenKind, key: Key) -> Option<ActionId>;
}
/// A native binding as the footer shows it: the footer filters on `key` and draws `text` and `label`.
pub(crate) struct Native { pub action: ActionId, pub key: Key, pub text: String, pub label: &'static str }
/// One key per action, each action's default, until the keymap's Keymap replaces it
/// ([dispatch.md](../../keymap/spec/dispatch.md)). Every default is native: feed answers [Key { key, native }].
pub(crate) struct DefaultKeys;
```

```rust
// crates/core/src/dashboard/text.rs — engineering:dashboard-work-lifecycle
/// Every string read from a repository, a child process, or a failure, before a screen places it in a cell:
/// each C0 control (U+0000-U+001F) but tab and line feed, DEL (U+007F), and each C1 control (U+0080-U+009F)
/// becomes the caret or `\u{..}` escape that names it (ESC -> "^["; U+009B -> "\u{9b}"); tab becomes one space.
/// A line feed is kept: a screen that draws one line splits or cuts there itself, and never draws it as a control.
pub(crate) fn safe(text: &str) -> Cow<'_, str>;
```

```rust
// crates/core/src/termination.rs — CommandError gains Dashboard(#[from] DashboardError), exit 1
pub enum DashboardError {
    #[error("the dashboard needs a terminal")] NoTerminal,
    #[error("terminal: {0}")] Terminal(#[source] io::Error),
}
```

## Interfaces

### The session

```text
# reference: TUI command.py, TUI app.py, TUI screens/workspace/screen.py:96-200, cli.py:440-442
dashboard::run(cx), one call from commands/dashboard.rs
 1  cx.interrupts.defer()
 2  the tracer's session starts (session-tracing.md)
 3  config_load::load(cx.files, cx.cwd) on the calling thread: a ConfigError, the workspace root not found included,
    is Termination::Config, exit 1, and nothing is drawn, as the reference fails while building its app, before the
    UI; Ok -> Session.launch. The KeyDispatch is built from it: DefaultKeys, or the keymap's Keymap from
    launch.config.keybindings, whose failure ends the command the same way (dispatch.md)
 4  cx.panics.hold(); cx.terminal.open(): NoTerminal -> DashboardError::NoTerminal; Io -> DashboardError::Terminal;
    nothing drawn
    an ending at step 3 or 4 goes through step 8 with that ending in place of Success: release, then pending()
    -> Interrupted
 5  thread::scope: the stack holds the workspace screen (workspace-screen.md), which starts its first refresh;
    keys.opened(Workspace)
 6  loop, each turn:
      a  every Done received without waiting: its diagnostics join the session's buffer, except an Init's, which
         are dropped (engineering:dashboard-init-isolation); then, unless work.accepts(ticket), it is handed to
         outcome.dropped(session) and dropped; else
         the screen whose id() is ticket.screen gets on_done, or, for an accepted (SESSION, Init), init::finish
         (init-run.md)
      b  each worker whose thread has finished is joined (Work, panics): one that panicked is Quit, and the session
         ends as step 8 says
      c  keys.fire_due(top kind, now), then each action to the top screen's on_action
      d  init::tick (init-run.md), then on_tick of every screen on the stack, top last
      e  a Transition other than Stay is applied at once: Push draws the new screen next turn and calls keys.opened;
         Pop returns to the one below, which renders its own state; Quit ends the loop; Pop of the last screen is
         Quit
      f  draw the top screen through PortBackend, with the footer and any open notification
      g  wait: terminal.next_event(min(TICK, keys.deadline().saturating_sub(now))); Resize redraws; a Key, as
         the terminal reports it (The binary's terminal), goes to the keymap and the screens unchanged:
           Ctrl+C or Ctrl+Q is Quit whatever the keymap holds (product:dashboard-keyboard-control; Ctrl+Q is the
           priority quit binding every Textual app of the reference's locked version inherits)
           otherwise each Fed of keys.feed, in order: Action(a) -> the top screen's on_action(a);
           Key { key, native } -> the top screen's on_key(key), and when it answers None, on_action(native) if
           there is one. A Transition other than Stay is applied as step e applies it; each Fed::Key after it then
           goes to the new top screen's on_key, and when that answers None, to its own native of that key, which
           keys.native(new top's kind, key) answers; each Fed::Action after it is dropped
      h  interrupts.pending() -> Quit
 7  quit: stop is set; the Terminal is dropped, restoring the terminal at once; the scope then joins every worker,
    a reconciliation run included (decision:workspace-dashboard/agent-view/action-concurrency), and writes nothing
    while it waits; nothing a worker finishes after Quit is shown or reported. A Ctrl+C typed during the wait is a
    SIGINT the terminal sends its foreground group: the binary notes it, and the children of the run in that group
    end by it
 8  cx.panics.release(); every buffered diagnostic, in the order recorded, is replayed to cx.err
    (diagnostics::replay); cx.interrupts.release(); then the ending, after which the binary's finish ends the
    session span (session-tracing.md, The binary's part):
      a worker panicked                   Termination::Internal(InternalError::Panic), its payload's text, exit 1, as
                                          fan_out answers one (decision:reference-crashes: the reference ends on an
                                          unhandled worker exception)
      interrupts.pending()                Termination::Interrupted, exit 130
      otherwise                           Termination::Success, exit 0
TICK = 100 ms: the spinner's frame time (TUI widgets/refresh_status.py:21)
a terminal I/O error after step 4 restores the terminal, joins as step 7 does, and ends DashboardError::Terminal
nothing the session does writes cx.out or cx.err before step 8: every Diagnostics it builds is over a buffer
step h reads pending() while deferred: process.rs's contract for Interrupts::pending gains that a command whose loop
outlives every child may read it there to end itself, as long as it reads it again after its release
```

Waiting for a reconciliation run at quit is a registered deviation of [init-run.md](../../agent-view/spec/init-run.md),
Quitting.

### Work

```text
# engineering:dashboard-work-lifecycle; registered deviation,
# decision:workspace-dashboard/overview/reference-corrections: the reference applies whichever worker finishes last
# (TUI screens/workspace/screen.py:136, @work(thread=True), not exclusive)
start      a scoped thread per piece of work; a refresh's probes run inside it on fan_out with STATUS_PROBES
           (engineering:bounded-fan-out); a newer start of the same kind on the same screen sets the older one's
           cancel flag, and accepts drops the older one's Done
polls      a screen's 30 s poll starts no work of a kind while work of that kind is running on it; only an explicit
           refresh supersedes running work. Registered deviation,
           decision:workspace-dashboard/overview/reference-corrections: the reference starts another every 30 s
           (TUI screens/workspace/screen.py:115, set_interval) and shows whichever finishes last
cancelled  read by every worker between probes and between repositories; once true, the worker returns at once with
           the Outcome it has, which accepts then drops; a child process already running is waited for
bound      engineering:dashboard-work-lifecycle: at most two workers of one screen and kind are alive, the latest and
           one cancelled one draining; a start while two are alive cancels the latest and is held as pending,
           replacing any start pending before it, and runs when step 6b joins the draining one. So held key repeats
           of r keep at most 2 x STATUS_PROBES probes of a screen alive
accepts    ticket.generation is the latest of (screen, kind), and that screen instance is on the stack, or the screen
           is SESSION; a Done for a popped screen or an older generation is dropped unread, so a closed screen gets
           no late update
running    the latest ticket of (screen, kind) is in `workers` and not in `sent`
panics     step 6b joins every handle whose thread is_finished, superseded workers' included: Err(payload) is a
           panic, its text kept for step 8; the hook, held since step 4, writes its report at step 8 after the
           terminal is restored, as it writes a fan_out worker's (rust.md, Errors); no library code catches the
           unwind. A panic inside a fan_out task comes back to its worker as fan_out's InternalError::Panic, which
           the worker re-raises
```

### Key dispatch

```text
# product:dashboard-layout-navigation; reference: TUI keybindings/actions.py (defaults), the Action table of
# context/winter/cli/usage/dashboard.md of winter-dev, Textual screen.py:459-499 (the footer)
DefaultKeys.feed     the action whose default key, for that screen, equals the key -> [Key { key, native: it }];
                     none -> [Key { key, native: None }]
DefaultKeys.deadline None: no default is a sequence
DefaultKeys.native   the action whose default key, for that screen, equals the key
footer               the screen's own_footer, then each Native of the dispatch whose key no own key repeats, that
                     the screen does not take (Screen::takes), whose action the screen handles (Screen::handles),
                     and that is not Ctrl+C or Ctrl+Q. With the default
                     keys that is: workspace r, L, t, M, q; worktree and standalone detail r, L, q; failure history
                     q, c, r; agent view q, r, i. Enter, ^k, ^j, and h, j, k, l are bound but not shown, and no screen
                     binds Esc. workspace.open_agent_matrix is handled, and M shown, once
                     epic:workspace-dashboard/agent-view's view exists, and agent_matrix.ws_init once its run does
own keys             each screen's leaf lists the keys its on_key takes; the keymap's actions.md lists them per screen
                     kind (product:dashboard-keyboard-control)
```

### The binary's terminal

```text
# crates/cli/src/terminal.rs — decision:workspace-dashboard/terminal-stack
open        /dev/tty for reading and writing, the process's stdin and stdout left alone (main holds stdout locked);
            ENXIO or ENOENT -> OpenError::NoTerminal; then raw mode, the alternate screen, the cursor hidden, and,
            where crossterm::terminal::supports_keyboard_enhancement answers true, the keyboard enhancement flag
            DISAMBIGUATE_ESCAPE_CODES pushed, as the reference's driver enables the kitty keyboard protocol
            (Textual drivers/linux_driver.py:277); bracketed paste enabled, as the reference's driver enables it
            (Textual drivers/linux_driver.py:145-147,285), so a paste arrives as one Paste event and never as keys
            a process with no terminal is refused: decision:functional-parity, the reference's library then runs
            unattached, drawing to stderr and reading stdin (Textual drivers/linux_driver.py:51-53,250-258)
draw        ratatui_crossterm::CrosstermBackend over the /dev/tty writer
next_event  crossterm::event::poll(timeout), then read; Key press and repeat events only, BackTab with Shift cleared;
            a Char with Shift becomes its uppercase with Shift cleared when the uppercase is one character, and is
            kept as it came otherwise (crossterm sets Shift on an uppercase letter, and in kitty mode reports
            Ctrl+Shift+s as Char('s') with Ctrl and Shift); Resize -> Resize; a Paste is skipped, as no screen of
            the reference handles one (Textual app.py:4111-4115); every other event is skipped and the
            wait continues for what is left of timeout, read with Instant. Mouse reporting is never enabled.
            Registered deviation, decision:workspace-dashboard/keyboard-only: the reference's driver enables the mouse
            (Textual drivers/linux_driver.py:248)
drop        bracketed paste disabled, the keyboard flag popped when pushed, cursor shown, the alternate screen left,
            raw mode off, each attempted whatever the one before answered; a panic on the main thread drops it while
            unwinding, before conclude writes
hold        HoldPanics of main.rs: hold sets a flag the hook reads; while set, a panic on an unarmed thread is kept
            (its message with location, and its backtrace as the process's variables ask) instead of going to the
            previous hook; release writes the kept reports to stderr through the previous hook's format, in order
```

### Architecture changes

```text
# context/architecture/structure.md of winter-workspace
modules      a row for commands/dashboard.rs and for dashboard and each child named in System, with what each may
             call; the rows of dashboard/collect.rs and dashboard/detail.rs are collection.md's and detail-screens.md's
             Architecture changes; the binary's files become five with src/terminal.rs, which reads the clock, so the
             files that read it become four
workers      dashboard/work.rs joins bootstrap.rs, fan_out.rs, and services/ as a place that starts scoped workers;
             every one is joined before dashboard::run returns
rust.md      Errors: the trace-flush thread's caught panic (session-tracing.md) joins the three tracer panics;
             HoldPanics joins the hook's description, a held panic written at release as a fan_out worker's is
dependencies the rows of System; `time` with `local-offset` for crates/cli/src/main.rs
```
