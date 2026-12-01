# Milestones

Where the platform is headed, as destinations in the work of the people it serves, in the order they are meant to be
reached. Each milestone names the epics needed to reach it; each epic's own status is the truth, so this is a plan, not
a status board. Once a milestone is reached, it moves to the [delivered ledger](./delivered.md).

## Winter shim (milestone:winter-shim)

A person can install the published `winter` executable from its release archive, fetch any Workspace, hub, or runner
release published for their machine as those products ship, and run it through that one entry point without building it
or arranging files by hand. Existing Python workspaces can keep using their implementation through explicit opt-in,
without adopting Rust Workspace. Missing components are explained without falling back to another implementation;
fetching verifies releases without changing version selections or leaving a failed installation usable. Maintainers can
build, verify, and publish the launcher through a repeatable release process.

| Epic                      | Status      |
| ------------------------- | ----------- |
| `epic:cli-foundation`     | delivered   |
| `epic:launcher-shim`      | delivered   |
| `epic:release-automation` | in-progress |
| `epic:component-install`  | planned     |

## Publish live (milestone:publish-live)

A person installs `winter` with `brew install c5xlabs/tap/winter`, and upgrades or uninstalls it the same way, without
downloading an archive or building anything. Each new platform release reaches the tap after a maintainer approves it,
so what Homebrew installs is always a release that has already been published and verified.

| Epic                | Status  |
| ------------------- | ------- |
| `epic:homebrew-tap` | planned |
