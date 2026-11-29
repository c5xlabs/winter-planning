# Workspace dashboard decisions

## Freshness boundary (decision:workspace-dashboard/freshness-boundary)

**Decider:** product owner and engineering

Freshness follows the reference tool: the overview refreshes on opening, every 30 s, and on demand, reloading
configuration each time, and keeps the last good value when the file is malformed. Detail views, keymaps, and
contributions stay as they were at launch.

## Contribution breadth (decision:workspace-dashboard/contribution-scope)

**Decider:** product owner

The binary loads no plugin: the tmux service badge is native, and every other `plugin.py`, plugin directory, and
plugin-contributed command is ignored with one notice. This is a registered deviation from the reference tool.
