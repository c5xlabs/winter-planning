# Milestones

Where the platform is headed, as destinations in the work of the people it serves, in the order they are meant to be
reached. Each milestone names the epics needed to reach it; each epic's own status is the truth, so this is a plan, not
a status board. Once a milestone is reached, it moves to the [delivered ledger](./delivered.md).

## Winter shim (milestone:winter-shim)

A person can install `winter` from its release archive and run Workspace, hub, or runner as each ships for their
machine, without looking up a version or building anything. Winter fetches and verifies a missing release on first use,
honours exact selections, and explains failures without running a partial installation or substituting another version.
People can choose defaults, manage installed versions, and work offline. Existing Python workspaces can keep their
implementation through explicit opt-in. Maintainers can build, verify, and publish the launcher through a repeatable
release process.

| Epic                                | Status      |
| ----------------------------------- | ----------- |
| `epic:cli-foundation`               | delivered   |
| `epic:launcher-shim`                | delivered   |
| `epic:release-automation`           | delivered   |
| `epic:component-install`            | in-progress |
| `epic:component-version-management` | ready       |

## Publish live (milestone:publish-live)

A person installs `winter` with `brew install c5xlabs/tap/winter`, and upgrades or uninstalls it the same way, without
downloading an archive or building anything. Each new platform release reaches the tap after a maintainer approves it,
so what Homebrew installs is always a release that has already been published and verified.

| Epic                | Status  |
| ------------------- | ------- |
| `epic:homebrew-tap` | planned |
