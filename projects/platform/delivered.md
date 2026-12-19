# Delivered

The record of the destinations the platform has reached, newest first, each with the epics that carried it there. It is
a record of what people can now do, not a status board.

## Winter shim (milestone:winter-shim)

A person can install `winter` from its release archive and run Workspace, hub, or runner as each ships for their
machine, without looking up a version or building anything. Winter fetches and verifies a missing release on first use,
honours exact selections, and explains failures without running a partial installation or substituting another version.
People can choose defaults, manage installed versions, and work offline. Existing Python workspaces can keep their
implementation through explicit opt-in. Maintainers can build, verify, and publish the launcher through a repeatable
release process.

| Epic                                | Notes                                                                                                                       |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `epic:cli-foundation`               | The `winter` executable: help, version, and a governed base to extend (#1)                                                  |
| `epic:launcher-shim`                | One `winter` for Workspace, hub and runner, at the version selected here; Python workspaces opt in (#14)                    |
| `epic:release-automation`           | Verified archives published through a candidate, with notes and traceable provenance (#35)                                  |
| `epic:component-install`            | `winter install`: verified fetch of exact or selected releases, rehearsal forks kept apart (#63)                            |
| `epic:component-version-management` | First run picks and saves a version; `list`, `current`, `which`, `run`, `use`, `update`, `uninstall`, and offline use (#81) |
