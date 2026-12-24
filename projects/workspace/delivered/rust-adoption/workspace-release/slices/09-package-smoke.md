---
name: package-smoke
external: github:paul-gross/winter#850
depends-on:
  - native-packages
---

# Reject incompatible staged archives before publication

Build the [native smoke job](../spec.md#distribution) for `product:publish-workspace`,
`product:complete-workspace-install` and `engineering:artifact-completeness`. Check the [archive](../spec.md#data)
against `engineering:platform/release-automation/release-asset-layout` and `wctx:release-runtime-baseline`.

## Change

- Collect [both staged inputs](../spec.md#verification-inputs) from the same run: the target archive and sidecar from
  the native build, and `sha256.sum` from the global build.
- Check the expected name, sidecar and aggregate digest against the compressed bytes. Apply the installer's bounds, path
  and entry rules and require the exact Workspace file set and static declaration before extracting.
- Run help and version from the extracted executable in a disposable directory on each native runner. Check Linux
  linkage and container runs, or macOS deployment target and signature, as applicable.
- Add the automated native smoke check and its local `release-smoke` workflow. Name the target and failed check on
  error.

## Acceptance

- `workspace:architecture` exercises local archive fixtures. Bad checksums, unsafe paths, links, duplicate or extra
  members, an invalid handoff and exceeded installer limits fail before execution.
- The automated native smoke check added here checks the host package against the full tag. A wrong binary version,
  failed help, dynamic Linux dependency, wrong macOS minimum or missing signature fails its applicable check.
- `workspace:architecture` checks the reusable workflow covers both architectures on each OS without emulation and
  fetches both artifact sets. A missing aggregate or missing target line fails even with a valid sidecar.
