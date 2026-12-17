# Workspace dashboard decisions

## Plugin sources (decision:workspace-dashboard/plugin-sources)

**Decider:** product owner

Installing a personal plugin in dotfiles enables it; workspace and extension plugins require a personal grant matching
the workspace, source directory, and plugin id so opening an unfamiliar checkout cannot enable its programs. When
enabled sources share an id, disable all matches and report their paths.

## Plugin protocol (decision:workspace-dashboard/plugin-protocol)

**Decider:** engineering and product owner

Use static TOML declarations to discover plugins without running them, and versioned JSON with a fresh process per
action or observation batch to keep each request's lifecycle bounded. Winter owns rendering and input, except when an
explicit terminal-mode action borrows the terminal until it exits.

## Plugin views (decision:workspace-dashboard/custom-screens)

**Decider:** product owner

Dashboard plugins supply actions and observations in existing views because the worktree badge and shortcut cover the
review workflow without a second navigation model or a persistent UI process. Authors can use an action to open richer
detail in a browser or separate terminal program.

## Incremental plugin support (decision:workspace-dashboard/plugin-rollout)

Ship each supported kind additively through the dashboard, because the Rust binary has no running plugin contract to
replace and an author can ship several kinds together. An older host must report unsupported kinds and keep independent
supported ones usable, but must never run an action missing its prerequisite.

## Terminal stack (decision:workspace-dashboard/terminal-stack)

**Decider:** product owner and engineering

The dashboard is built on ratatui, with crossterm as its terminal backend. ratatui only draws, so the library keeps the
dashboard's screens, focus, and event loop, and the binary alone puts the terminal into raw mode and reads its input, as
the library may not touch the process. ratatui was chosen over cursive, iocraft, tui-realm, and AppCUI-rs: it is the
most used and most actively maintained of them, it needs no asynchronous runtime, its table widget fits a dashboard made
of tables, and a screen renders into a buffer a test can read without a terminal. Focus, the screen stack, and key
dispatch are the dashboard's own, which the keymap's sequences and timeouts need under any library.

## Keyboard only (decision:workspace-dashboard/keyboard-only)

**Decider:** product owner

The dashboard is driven from the keyboard alone and ignores mouse input, where the reference tool's terminal library
enables the mouse, so a click there moves a table's cursor or focus or opens a cell, and the wheel scrolls. The terminal
keeps its own selection, so text on the screen can be selected and copied as in any other terminal program.

## Freshness boundary (decision:workspace-dashboard/freshness-boundary)

**Decider:** product owner and engineering

Freshness follows the reference tool: the overview refreshes on opening, every 30 s, and on demand, reloading
configuration each time, and keeps the last good value when the file is malformed. Detail configuration, keymaps and
plugin registrations stay as they were at launch; detail data and plugin observations follow their screen's refresh.

## Contribution breadth (decision:workspace-dashboard/contribution-scope)

**Decider:** product owner

The parity build loads no plugin: the tmux service badge is native, and every other `plugin.py`, plugin directory, and
plugin-contributed command is ignored silently; nothing reports that a plugin was not loaded, and a `[keybindings]`
entry naming a plugin action is ignored without a report. This is a registered deviation from the reference tool. The
native badge shows where the tmux provider is active, as the reference's shows where the tmux extension is installed.
