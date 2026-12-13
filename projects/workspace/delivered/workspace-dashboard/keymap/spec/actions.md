# Actions

The named actions a `[keybindings]` entry can rebind, each with the one screen kind it is bound on and its default key
spec, the ids that name no action, and the keys that are not remappable. The grammar of a key spec is
[key-specs.md](./key-specs.md); resolving `[keybindings]`, its reports, and key dispatch are
[dispatch.md](./dispatch.md). `ScreenKind`, `ActionId`, and `Screen` are [runtime.md](../../overview/spec/runtime.md),
Domain; what each screen does with an action is its leaf's:
[workspace-screen.md](../../overview/spec/workspace-screen.md),
[detail-screens.md](../../overview/spec/detail-screens.md), [error-history.md](../../overview/spec/error-history.md),
and [agent-view.md](../../agent-view/spec/agent-view.md). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of the `winter-dev` repository at `6c2eca0`; "TUI" is `modules/tui/` and "KB" is
`modules/tui/keybindings/`. The ids and defaults are those the reference documents in
`context/winter/cli/usage/dashboard.md` of `winter-dev`, Keybindings.

## Domain

```rust
// crates/core/src/dashboard/keymap/actions.rs — product:dashboard-keyboard-control
/// A remappable action: its config id, the one screen kind it is bound on, its default key spec (key-specs.md),
/// and its footer label, when the footer shows it.
pub(crate) struct Action {
    pub id: ActionId,
    pub screen: ScreenKind,
    pub default: &'static str,
    pub footer: Option<&'static str>,
}
/// Every remappable action, in the order of Registry. Within one screen kind this order breaks a collision
/// (dispatch.md, Reports) and orders the footer (dispatch.md, Natives).
pub(crate) const ACTIONS: &[Action];
/// An id with this prefix names an extension action: never bound and never reported
/// (decision:workspace-dashboard/contribution-scope).
pub(crate) const EXTENSION_PREFIX: &str = "plugin.";
```

## Data

### Registry

`ACTIONS`, in this order. A default is written in the key-spec grammar and parses with any valid leader; none uses
`<leader>`. What a screen does with each action is its leaf's. The ids are config-addressable from
`[keybindings.bindings]`; the dashboard topic documents them (The keymap topic).

| Id                            | Screen kind  | Default   | Footer         |
| ----------------------------- | ------------ | --------- | -------------- |
| `workspace.refresh`           | `Workspace`  | `r`       | `Refresh`      |
| `workspace.open_log`          | `Workspace`  | `L`       | `Log`          |
| `workspace.cycle_layout`      | `Workspace`  | `t`       | `Cycle layout` |
| `workspace.open_agent_matrix` | `Workspace`  | `M`       | `Agent matrix` |
| `app.quit`                    | `Workspace`  | `q`       | `Quit`         |
| `worktree.open_detail`        | `Workspace`  | `<enter>` | none           |
| `workspace.jump_prev`         | `Workspace`  | `<C-k>`   | none           |
| `workspace.jump_next`         | `Workspace`  | `<C-j>`   | none           |
| `worktree.refresh`            | `Worktree`   | `r`       | `Refresh`      |
| `worktree.open_log`           | `Worktree`   | `L`       | `Log`          |
| `worktree.back`               | `Worktree`   | `q`       | `Back`         |
| `worktree.cursor_left`        | `Worktree`   | `h`       | none           |
| `worktree.cursor_down`        | `Worktree`   | `j`       | none           |
| `worktree.cursor_up`          | `Worktree`   | `k`       | none           |
| `worktree.cursor_right`       | `Worktree`   | `l`       | none           |
| `standalone.refresh`          | `Standalone` | `r`       | `Refresh`      |
| `standalone.open_log`         | `Standalone` | `L`       | `Log`          |
| `standalone.back`             | `Standalone` | `q`       | `Back`         |
| `agent_matrix.refresh`        | `Agents`     | `r`       | `Refresh`      |
| `agent_matrix.ws_init`        | `Agents`     | `i`       | `ws init`      |

```text
# reference: KB/actions.py:61-95 (ids, defaults, labels, show), KB/actions.py:98-104 (the known ids)
worktree.open_detail is bound on the workspace screen, under the worktree id the reference gives it
app.quit is bound on the workspace screen alone; a detail screen's q is its back action
ScreenKind::History has no Action
```

### Ids that name no action

```text
# reference: KB/actions.py:107-134, KB/resolver.py:59-65, TUI screens/workspace/screen.py:124-131
plugin.<name>   every id starting with EXTENSION_PREFIX: bound to nothing, reported nowhere
                # registered deviation, decision:workspace-dashboard/contribution-scope: the reference binds
                # plugin.<name> to a loaded plugin's action and reports one that names no loaded plugin's action
any other id    an id of keybindings.bindings that is no Action id: the Unknown report of the workspace screen
                (dispatch.md, Reports); it binds nothing and changes no other binding
```

### Fixed keys

No `Action` stands for these keys, so no `[keybindings]` entry rebinds them, and an entry naming one of them, such as
`history.clear`, is an unknown id. Where each sits in the order a key goes through is dispatch.md, Order of a key.

```text
# product:dashboard-keyboard-control
Ctrl+C, Ctrl+Q  every screen: Quit, before the keymap (runtime.md, The session, step g)
                # reference: TUI app.py:22-24; Textual 8.2.4 app.py:454-462, the priority quit every App inherits
own keys        the keys a screen's Screen::on_key takes; each screen's leaf holds the one list of them:
                  Workspace   workspace-screen.md, Keys on_key takes
                  Worktree    detail-screens.md, The worktree detail
                  Standalone  detail-screens.md, The standalone detail
                  History     error-history.md, Keys: its q, c, and r, and no Action is bound there
                  Agents      agent-view.md, Focus and keys: its q
                # reference: TUI screens/error_log/screen.py:23-27, TUI screens/agent_matrix/screen.py:136-138
                # (class BINDINGS), Textual 8.2.4 screen.py:270-274 and widgets/_data_table.py:273-285 (Tab,
                # Shift+Tab, and the tables' keys), and the tables' BINDINGS of TUI screens/workspace and
                # screens/agent_matrix
```

## The keymap topic

```text
# crates/core/topics/dashboard.md, its Keybindings section, owned here and reached by the hook line of
# workspace-screen.md, The dashboard topic; product:dashboard-keyboard-control; reference:
# context/winter/cli/usage/dashboard.md and configuration/tui.md of winter-dev, Keybindings
actions        a table of every Action: id, screen, default key spec, footer label; plugin.<name> ids are ignored
               without a report while the dashboard loads no extension
table          [keybindings] with leader (what <leader> expands to; default "\\") and timeoutlen (milliseconds to
               wait for a sequence's next key; default 1000), and [keybindings.bindings] mapping quoted action ids to
               key specs; config.local.toml replaces the shared bindings table whole; read once at launch, so a
               change takes effect after a restart (decision:workspace-dashboard/freshness-boundary)
grammar        bare keys (case is the shifted key); the names of key-specs.md, Grammar; <C-…>, <A-…> or <M-…>,
               <S-…>, combined, <S-x> on a letter being the uppercase letter; <leader>; sequences of these; a complete
               binding that also starts a longer sequence runs when timeoutlen passes without another key
fixed          Ctrl+C and Ctrl+Q quit on every screen; the failure history's q, c, r and the agent view's q are not
               actions; a screen's own navigation keys win over a native single-key binding on the same key, and
               a key that starts a sequence of that screen, or is bound alone while it appears in one, is taken by
               the keymap before the screen sees it
reports        each a notification when the screen that holds the action opens, the action keeping its default: an
               invalid key spec; an unknown action id, on the workspace screen; two actions of one screen on the same
               key, naming the one that runs; none discards another binding; a leader that does not parse stops the
               dashboard before it opens, exit 1
```
