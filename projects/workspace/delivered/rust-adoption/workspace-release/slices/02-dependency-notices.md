---
name: dependency-notices
external: github:paul-gross/winter#843
depends-on:
  - component-metadata
code:
  - winter-workspace/crates/dev/src/lib.rs::main_to
  - winter-workspace/crates/dev/src/architecture.rs::workflow
  - winter-workspace/crates/dev/src/architecture.rs::documented_commands
---

# Render the notices shipped with Workspace

Add the offline notices command and freshness check from [Workspace build](../spec.md#workspace-build) for
`product:publish-workspace` and `engineering:release-consumer`. Workspace owns its tool pins under
`decision:platform/release-automation/per-repo-release-tooling`.

## Change

- Bootstrap the pinned, checksum-verified `cargo-about` binary. Generate `THIRD-PARTY-NOTICES.md` from the locked
  production graph across release targets, excluding private members and test tools.
- Add `cargo dev notices` to the driver, its guidance and documented-command checks. In read-only CI, run the pinned
  renderer on the [dependency fixture](../spec.md#verification-inputs) and compare a fresh production rendering to the
  committed file.

## Acceptance

- `workspace:architecture` checks the driver invocation and workflow wiring with a stand-in. A failed render fails the
  command.
- The pinned offline renderer check added here includes the target-specific production dependency and excludes the
  private member and test-only dependency, even when the committed output is fresh.
- The tool bootstrap added here rejects a bad digest before execution. The notices freshness check rejects stale output.
  Repeating the offline render on the same lockfile leaves the file unchanged.
- `workspace:manual-gates` confirms the existing gates still report injected failures in a scratch checkout without
  release tools.
