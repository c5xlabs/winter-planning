---
name: prove-version-races
external: github:c5xlabs/winter#103
depends-on:
  - versionless-install
  - run-command
  - first-launch
  - update-command
  - uninstall-command
---

# Prove publication and retirement across processes

Exercise [Host and fixture bindings](../spec.md#host-and-fixture-bindings),
[Default changes](../spec.md#default-changes) and [Cache](../spec.md#cache) across real process boundaries.
`engineering:version-fixtures` must distinguish a committed choice from interrupted work for
`product:first-run-install`, `product:component-update` and `product:remove-component-version`.

## Change

- Use isolated callers sharing the same roots. Order competing commands with held fixture responses and process-owned
  locks. Record exact release requests, launch identities, replies and final published state.
- Exercise process death on either side of the real adapters' rename barriers. Keep these tests separate from CLI
  service cases and use no sleeps or production switches.
- Register the competing-process and interruption cases in `context/standards/testing.md`.

## Acceptance

- Two first runs offered different stable winners launch the first saved release. Only its writer announces it. An
  independent default can change during a held download and both edits survive: `winter:service-test`.
- A competing same-role edit during `use`, or an edit to a later role during all-role update, survives. The stale caller
  gives retry guidance, successful updates remain and a first-run default is eligible: `winter:service-test`.
- Race removal with publication from `install <role> latest`, a default commit and `run`. No partial launch or new
  dangling default results. Another workspace's pin to a removed release gets an offline hint and fetches exactly its
  pin online: `winter:service-test`.
- Kill the holder before and after each rename. Readers see complete old or new configuration and complete or absent
  entries. A fresh caller acquires the locks and reclaims abandoned data without restoring a detached release:
  `winter:unit-test` with isolated adapter processes.
- Both configurations pass with the package graph and notices intact on the CI matrix: `winter:check`,
  `winter:manual-ci`.
