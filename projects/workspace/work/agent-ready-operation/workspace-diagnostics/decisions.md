# Workspace diagnostics decisions

## Python version check (decision:agent-ready-operation/workspace-diagnostics/python-probe)

**Decider:** product owner

The reference tool's `python version` check is dropped. It reported whether the Python running the tool was 3.13 or
newer, and under `decision:rust-replacement` no first-party behaviour needs Python, so the check would only warn about
something the workspace no longer uses.

## Degraded diagnostic startup (decision:agent-ready-operation/workspace-diagnostics/degraded-startup)

**Decider:** product owner

As in the reference tool, a configuration that cannot be loaded ends `winter doctor` with the ordinary configuration
error before any check runs. The error already names the file and the cause, and the other checks have nothing reliable
to read without a loaded configuration.

## Rollout while checks land (decision:agent-ready-operation/workspace-diagnostics/hidden-until-complete)

**Decider:** engineering

`winter doctor` is registered hidden, so help and completion leave it out while it still lacks some of the reference
tool's checks, and it becomes visible in the change that lands the last of them. A visible command that silently skipped
checks would report a workspace healthy that the reference tool would fail.
