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
- Include [Component rehearsal](../spec.md#component-rehearsal) in the exercise and tooling guidance. Show the
  `WINTER_<ROLE>_RELEASE_REPO` spelling for each role and explain that only the matching exact install uses it. Set both
  fixture bases and a temporary `XDG_CACHE_HOME`, fetch a candidate against the fork's checksum, then run the selected
  version with the reported home.

## Acceptance

- The install exercise succeeds as written from a bootstrapped checkout: `winter:manual`.
- The rehearsal runs the fork's stand-in from the reported home, then the official stand-in from the original home,
  without changing a selection or contacting GitHub: `winter:manual`.
- Every new route and citation resolves: `winter:manual-context-references`.
- The documents pass formatting and lint: `winter:check`.
