---
name: native-packages
external: github:paul-gross/winter#849
depends-on:
  - dependency-notices
  - note-validation
---

# Build the native distribution assets

Configure [Distribution](../spec.md#distribution) and the [asset layout](../spec.md#data) for
`product:publish-workspace`, `engineering:release-consumer` and `engineering:artifact-completeness`. Use
`engineering:cli-runtime-baseline` and `decision:platform/release-automation/release-build-baseline`.

## Change

- Clarify the [release boundary](../spec.md#verification-inputs) in `AGENTS.md` and contributor guidance. Local builds
  stay uninstalled. Run packaged binaries only in disposable directories outside real workspaces. Limit release-test
  installs to the isolated CI tap and temporary launcher homes.
- Pin and verify the `cargo-dist` tool. Configure local distribution builds for the four native targets with static musl
  on Linux and the shared deployment target and ad-hoc signing on both macOS architectures.
- Package the CLI and its handoff declaration with the license, notices, README and changelog. Generate the checksum
  assets, distribution manifest and Workspace formula.
- Add a local distribution plan check. Leave the tag trigger and generated workflow to `release-workflow`.

## Acceptance

- The distribution plan check added here finds the four [archive and sidecar pairs](../spec.md#data), aggregate checksum
  and formula for candidate and stable builds. The plan lists no source archive or auxiliary package.
- A local `cargo-dist` build on the native host produces its archive with the executable and verbatim declaration. The
  archive contains the committed notices once and no separate provider or context installation.

## Out of scope

- Executing every packaged binary on its baseline belongs to `package-smoke`.
