# Can a Rust binary in an extension repository add a TUI inside Winter?

**Exploratory.** Not with today's dashboard. A host that understands a common message format could support new tabs
without recompiling Winter for each extension. The first approach worth trying is a separate executable. The examples
below sketch possibilities, not an adopted design, manifest format, or SDK.

## Where the boundary is today

Winter already discovers configured extensions and reads `winter-ext.toml` from their repositories. That gives it a
place to look for tab declarations. It does not give an executable a way to register a screen. In Winter Workspace's
`crates/core/src/dashboard.rs`, `Screen` is crate-private and draws into the host's Ratatui frame. The `plugin.`
keybinding prefix in `dashboard/keymap/actions.rs` is reserved; it does not dispatch to live plugins.

The Workspace binary controls terminal modes and reads input. The dashboard manages focus, key dispatch, and drawing
(`decision:workspace-dashboard/terminal-stack`). Starting a second TUI on the same terminal would give two event loops
control of the same keys and cursor. Handing the terminal over to an action would take the engineer out of the tab.

The [contributions decision](../../../contributions/decisions.md) keeps extension code outside Workspace and brings data
back from external programs. A whole tab could use that same boundary for a conversation lasting many keystrokes.

## Three ways to supply a tab

- **Compiled-in Rust** gives a screen direct access to existing widgets and state. Shipping a new screen requires a
  Winter build and ties the author to private APIs. It is a useful comparison for responsiveness.
- **Separate executable** lets the author release an ordinary Rust binary and use native libraries. Versioned messages
  over stdin and stdout avoid a shared Rust ABI and leave other languages possible. The cost is managing processes,
  compatibility, and the amount of data sent per redraw.
- **WebAssembly** could limit access to files and the network through explicit capabilities. It still needs an event and
  rendering interface, plus a runtime and a way to grant access to services such as GitHub. It is worth revisiting if
  running less trusted extensions becomes the main concern.

## A GitHub pull requests tab

Suppose the GitHub extension shipped a binary alongside this proposed entry in `winter-ext.toml`:

```toml
[[dashboard.tabs]]
id = "github.pull-requests"
title = "Pull requests"
binary = "bin/github-prs"
protocol = 1
```

Winter could list the tab from metadata alone. On first selection it would start the extension-relative executable,
check for a shared protocol version, and send the repository context and available content bounds. With no compatible
version, the tab could name the mismatch and suggest which component to update. Stdout would carry messages only;
diagnostics would go to stderr.

Winter would keep the terminal, theme, tab switching, global shortcuts, layout bounds, and footer. It could forward
resize events and unclaimed input to the focused tab. The extension would fetch pull requests, own the filter and
selection, and handle local actions. A hypothetical `winter-tui` Rust SDK could hide the message loop and offer reusable
components. In pseudocode:

```rust
use winter_tui::{run, Event, Table};

fn main() {
    let mut prs = PullRequests::default();
    run(move |event, ui| {
        match event {
            Event::Open(repo) => prs.fetch_async(repo),
            Event::Key(key) => prs.handle_key(key),
            Event::Resize(bounds) => prs.fit_columns(bounds),
            _ => {}
        }
        ui.show(Table::new(prs.filtered_rows()).selected(prs.selection()));
        ui.footer_hint("Enter: details");
    });
}
```

With **semantic widgets**, the binary sends rows, selection, and hints. Winter draws them consistently, but an author
needs host support for a new widget. With **off-screen Ratatui cells**, the binary draws into a private buffer and sends
styled cells or changed regions. That allows custom layouts at the cost of more traffic and agreement on text width and
styling. Either way, Winter could clip content to the assigned rectangle and reject terminal control sequences. The
binary never needs raw terminal access.

## What to learn from one prototype

Build just the pull requests tab in a separate repository against a fixed prototype host. Start with semantic widgets.
Filter the queue, inspect a row, resize, switch to a native tab, and return. Keeping the child alive but pausing updates
while hidden could preserve the selection. Replace the extension binary between sessions and try the same workflow
without rebuilding the host.

Measure input lag and update volume during a large refresh. Cap message sizes and queue depth, coalesce superseded
frames, and keep reads off the input loop. Try a stalled child, malformed output, and an unexpected exit: can the
engineer still switch tabs and restart just the failed one? A subprocess contains ordinary crashes, **not untrusted
code**. A native executable can still use the user's permissions, so launching it requires trust in its source.
