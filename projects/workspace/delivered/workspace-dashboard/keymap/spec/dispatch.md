# Dispatch

The `Keymap`: built once from `[keybindings]` at launch, it replaces runtime.md's `DefaultKeys` as the session's
`KeyDispatch`. It resolves each screen kind's bindings, reports invalid specs, unknown ids, and collisions when a screen
opens, matches keys and sequences with a timeout, and answers the footer's natives. The actions and fixed keys are
[actions.md](./actions.md); the grammar, matching, and key text are [key-specs.md](./key-specs.md). runtime.md is
[runtime.md](../../overview/spec/runtime.md): `KeyDispatch`, `Fed`, `ActionId`, `Screen` (with `on_key`, `takes`, and
`own_footer`), `ScreenKind`, `Session`, `Notices`, and `Notice` are its Domain, the one declaration of each; the loop
and the order it delivers `Fed` in are its The session; the footer's composition is its Key dispatch. `Keybindings` is
[discovery-and-loading.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/discovery-and-loading.md).
Reference locations are paths under `tools/winter-cli/src/winter_cli/` of the `winter-dev` repository at `6c2eca0`;
"TUI" is `modules/tui/` and "KB" is `modules/tui/keybindings/`. Textual locations are of Textual 8.2.4, the version the
reference's `uv.lock` holds. Message wording is the binary's own (`decision:functional-parity`).

## System

```text
crates/core/src/dashboard/keymap.rs          Keymap: Build, Reports, the chord engine, Natives
crates/core/src/dashboard/keymap/actions.rs  actions.md
crates/core/src/dashboard/keymap/spec.rs     key-specs.md
crates/core/src/dashboard/keys.rs            runtime.md's; DefaultKeys is removed once Keymap is the session's
```

| Package                 | Dependency                   | Used by                                   |
| ----------------------- | ---------------------------- | ----------------------------------------- |
| `winter-workspace-core` | `unicode-general-category` 1 | `dashboard/keymap/spec.rs`: `str.isalpha` |

## Domain

```rust
// crates/core/src/dashboard/keymap.rs — product:dashboard-keyboard-control
pub(crate) struct Keymap {
    timeout: Duration,                       // keybindings.timeoutlen ms; 0 for a value of 0 or below
    bound: Vec<(ScreenKind, Bound)>,         // Workspace, Worktree, Standalone, Agents; History has none
    reports: Vec<(ScreenKind, Vec<String>)>, // Reports, computed by build
    held: Option<Held>,
}
/// One screen kind's resolved bindings (Build, step 4).
struct Bound {
    natives: Vec<(Key, ActionId)>,           // single keys no sequence of the kind holds; the first of a key runs
    singles: HashMap<Key, ActionId>,         // single keys some sequence of the kind holds; the last of a key runs
    sequences: HashMap<Vec<Key>, ActionId>,  // two keys or more; the last of a sequence runs
}
/// The keys fed so far of a sequence not yet complete.
struct Held { screen: ScreenKind, keys: Vec<Key>, deadline: Duration }

impl Keymap {
    /// Build; Err only for a leader that does not parse.
    pub(crate) fn build(keybindings: &Keybindings) -> Result<Keymap, ConfigError>;
}
impl KeyDispatch for Keymap {
    /* feed, deadline, fire_due: Chord engine; opened: Reports; natives: Natives; native: the first native of `key`
       on `screen` (Build, step 4), read without feeding (Order of a key, step 3) */
}
```

## Interfaces

### Build

```text
# reference: KB/resolver.py:67-107,166-172, KB/mixin.py:26-44, container.py:1286-1291 (one resolver for the run)
# decision:workspace-dashboard/freshness-boundary: dashboard::run calls
# Keymap::build(&session.launch.config.keybindings) once, at runtime.md, The session, step 3, before the terminal
# opens. Nothing rebuilds it: an overview refresh
# reloads the configuration for what it shows and leaves the keymap as built, so a changed [keybindings] takes
# effect at the next launch.
1  leader = parse_leader(keybindings.leader); Err(reason) -> ConfigError::Leader { leader, reason }: the command
   ends Termination::Config, exit 1, as step 3 ends a failed load; nothing is drawn
   # decision:parallel-workspaces/workspace-configuration/unhandled-reference-failures: the reference parses the
   # leader with every spec it resolves, defaults included, and ends with the KeySpecError unhandled when the
   # workspace screen mounts (KB/resolver.py:172, KB/keyspec.py:94-98), whether or not a binding uses <leader>
2  timeout = keybindings.timeoutlen ms; a value of 0 or below is 0, so a held sequence fires at the next turn
3  for each screen kind with actions, each Action of that kind in ACTIONS order:
     value = the value of the first (id, value) of keybindings.bindings whose id is action.id
     none  -> parse(action.default, leader)
     some  -> parse(spec_text(value), leader); Err(reason) -> parse(action.default, leader), and an Invalid report
   an action's resolution reads no other entry, so an invalid or unknown entry changes no other binding
4  for each screen kind with actions, its Collision reports over the step 3 keys, then its Bound:
     tokens     every key of every sequence of the kind
     sequences  each sequence -> its action, inserted in ACTIONS order, a later one replacing an earlier
     singles    each one-key spec whose key is in tokens -> its action, inserted in ACTIONS order, the same way
     natives    each one-key spec whose key is not in tokens, with its action, in ACTIONS order
5  the Workspace reports end with the Unknown reports
```

### Reports

```text
# reference: KB/resolver.py:59-65,77-81,110-164; TUI screens/workspace/screen.py:117-134,
# screens/worktree_detail/screen.py:94-95, screens/standalone_detail/screen.py:90-91,
# screens/agent_matrix/screen.py:175-176
when       opened(kind, now, notices) posts the reports of kind; runtime.md calls it at step 5 and at each Push:
           the workspace screen's at the start of the session, once; a detail screen's and the agent view's at each
           open, again at a reopen; the failure history has none. opened changes no binding and no hold
notice     Notice { severity: Error, title: Some("keybindings"), text: the report }, lasting 8 s, one per report
order      Invalid reports in ACTIONS order, Collision reports in the order of each key's first action, then, on the
           workspace screen alone, Unknown reports in the document order of keybindings.bindings
elsewhere  no report enters the failure history, the log, or cx.err; a report changes no binding but its own
           action's, which keeps its default

Invalid    keybindings: action <repr id>: invalid key spec <repr spec> (<reason>); using default <repr default>
           one per action of the kind whose entry does not parse; reason is the KeySpecError
Unknown    keybindings: unknown action id <repr id> in config; ignored
           one per id of keybindings.bindings that is no Action id and does not start with EXTENSION_PREFIX; an
           id with that prefix is ignored with no report (decision:workspace-dashboard/contribution-scope)
Collision  keybindings: <ids> all bind <repr keys>; only <winner> takes effect
           one per key or sequence two actions or more of one screen kind resolve to; actions of different screen
           kinds never collide, as only the top screen's bindings are active
           ids     those actions' ids, sorted, joined by ", "
           keys    key text of the key or sequence (key-specs.md, Key text)
           winner  the one that runs: for a native, the first of them in ACTIONS order; for a sequence or a
                   single, the last
           # the reference's text says "only the last takes effect"; for a native, Textual runs the first binding
           # bound on a key (Textual binding.py:346-376 appends, app.py:3947-3956 runs the first), so the text names
           # the action that runs (decision:functional-parity); which action runs is the reference's
an invalid entry whose default then shares a key with another action is reported both as Invalid and in a Collision
```

### Order of a key

```text
# reference: Textual app.py:4105-4107 (priority bindings, then the key goes to the focused widget and bubbles to
# the screen), KB/mixin.py:46-65 (the screen's on_key runs the chord engine; a key it consumes goes no further),
# Textual app.py:4310-4312 and 3935-3956 (an unconsumed key reaches the bindings, from the focused widget up to the
# screen: the widget's own keys, the screen's class BINDINGS, then those bound at mount; the first that runs wins)
1  Ctrl+C or Ctrl+Q: Quit, before feed, whatever the keymap holds or is holding (runtime.md, The session, step g)
2  feed (Chord engine); runtime.md, step g, delivers each Fed in order: Action to on_action; Key to the top screen's
   on_key, then, when it answers None, to native
3  after a Transition, a Fed::Key goes to the new top screen's on_key, then to that screen kind's native of the key:
   Keymap::native(new kind, key), which reads the first native of the key and feeds nothing, so the hold is
   untouched; a Fed::Action after it is dropped
   # decision:functional-parity, behaviour that exists only as an artifact of Textual's message dispatch: the
   # reference runs that second action on the screen it was fed on, now covered (KB/mixin.py:62-65)
   # reference: the breaking key reaches the bindings of the screen the prefix's action pushed or uncovered
   # (Textual app.py:3078 changes the stack at once, then app.py:4310-4312 reads self.screen's bindings)
a key the chord engine takes never reaches on_key: a fixed key that is also a key of some sequence of that screen
kind, such as the agent view's q under agent_matrix.refresh = "qq", is held as that sequence's first key
a native whose key the screen takes runs only when on_key answers None: workspace.refresh bound to j does not run
while a table of the overview, whose own j moves the cursor, has focus
```

### Chord engine

```text
# reference: KB/chord_engine.py:65-110, KB/mixin.py:46-73
feed(screen, key, now)
  0  key = normalize(key); a held sequence of another screen kind is dropped, firing nothing
     # decision:functional-parity, behaviour that exists only as an artifact of Textual's per-screen timers: the
     # reference's hold stays on the screen that set it and fires there, covered, at its timeout (KB/mixin.py:58-73)
  1  candidate = the held keys, then key
  2  candidate is a sequence of screen and no longer sequence starts with it:
       the hold ends; [Action(its action)]
  3  some longer sequence of screen starts with candidate, whether or not candidate is itself a sequence:
       held = candidate, deadline = now + timeout; []
  4  something is held: the hold ends; resolve(the held keys), then feed(screen, key, now) again from step 1 with
     nothing held: the key that broke the sequence is matched as a first key, and may itself start a new hold
  5  key is a single of screen: [Action(its action)]
  6  otherwise: [Key { key, native: the first native of key on screen, or None }]
resolve(keys)  keys is a sequence -> [Action(its action)]; keys is one key that is a single -> [Action(its action)];
               otherwise [] (an incomplete prefix such as "ab" of "abc" runs nothing)
History        has no Bound: no sequence, single, or native, so every key there is [Key { key, native: None }]
deadline()     the held deadline; None when nothing is held
fire_due(screen, now)
  held, held.screen == screen, now >= deadline -> the hold ends; resolve(the held keys) as ActionIds
  held of another screen kind                  -> dropped; []
  otherwise                                    -> []
# product:dashboard-keyboard-control: a binding that is a complete action and the prefix of a longer sequence runs
# when the timeout passes without another key (step 3, then fire_due), or when a key that extends nothing arrives
# (step 4)
```

The loop waits at most until `deadline()` (runtime.md, The session, step g), so a held sequence fires within one turn of
its deadline.

### Natives

```text
# reference: KB/mixin.py:30-37 (only natives are bound where Textual's Footer reads; sequences and singles are
# not), Textual screen.py:459-499 (the first binding of a key is the one shown, shown or hidden);
# product:dashboard-layout-navigation
natives(screen)  a runtime.md Native { action, key, text: key_text(key), label } for each Action of screen's kind,
                 in ACTIONS order, that is the first native of its key and whose footer is Some; History -> []
                 an action bound as a sequence or a single, or after another native of the same key, is not among
                 them: rebound to a sequence, it leaves the footer
the footer       runtime.md, Key dispatch, footer: the screen's own_footer, then these natives less those whose key
                 an own key repeats, whose key the screen takes (Screen::takes), whose action the screen does not
                 handle (Screen::handles), or whose key is Ctrl+C or Ctrl+Q
```

## Architecture changes

```text
# context/architecture/structure.md of winter-workspace
modules       dashboard/keymap.rs: Keymap; calls dashboard/keymap/actions.rs, dashboard/keymap/spec.rs,
              dashboard/keys.rs, dashboard/terminal.rs (Key), dashboard.rs (ScreenKind, Notices), config_model
              (Keybindings), and termination (ConfigError, KeySpecError, repr)
              dashboard/keymap/actions.rs: ACTIONS; calls dashboard/keys.rs (ActionId) and dashboard.rs (ScreenKind)
              dashboard/keymap/spec.rs: the grammar; calls dashboard/terminal.rs (Key),
              termination (ConfigValue, KeySpecError, float_repr, repr), toml, and unicode-general-category
dependencies  winter-workspace-core: unicode-general-category 1, used by dashboard/keymap/spec.rs alone
```
