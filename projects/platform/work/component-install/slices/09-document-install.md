---
name: document-install
depends-on:
  - install-command
external: github:c5xlabs/winter#72
---

# Document how installation changes

Give people and agents working in the `winter` repository the installation counterparts of its dispatch guidance, under
`decision:component-install/cache-write-boundary`, serving `product:governed-context`, and the install exercise the
spec's [System](../spec.md#system) table names, now that the command has landed.

## Change

- In `context/architecture/changes.md`, add where each installation change goes: the role table and asset names in
  `install/github.rs`, the cache protocol in `install/cache.rs`, what an archive must declare in `install/cache.rs` and
  the harness archive builder, and a bound in `Limits`.
- Add the `install` row to the checkout CLI's route table in `context/tooling/development.md`: it reads selections and
  the XDG directories, writes the caller's version cache, and reaches the release source.
- Add an install exercise to `context/verification/exercises.md` under `winter:manual`: the production executable
  fetches a release from a locally served fixture archive into a temporary cache, the selection files are unchanged, and
  the cached release runs. The `winter:manual` scope line in `context/verification/matrix.md` names installation.

## Acceptance

- The install exercise succeeds as written from a bootstrapped checkout: `winter:manual`.
- Every new route and citation resolves: `winter:manual-context-references`.
- The documents pass formatting and lint: `winter:check`.
