---
name: reference-timings
external: github:paul-gross/blizzard#2609
depends-on:
  - starter
  - scale-proof
---

# Reference build times and the hub data modes (operator)

Operator work: the times must be measured on the reference machine, which no fleet worker can choose to run on, and
`hub-data-modes.md` is in the workspace repo, which no fleet worker edits. It is filed as a `blizzard:manual` issue,
blocked by the two slices it builds on, and blocks none. It delivers the time bounds of `engineering:bulk-apply` and the
reach and build-time bullets of `product:fixture-scale`, and the `hub-data-modes.md` row of spec
[Workspace and harness changes](../spec/starter-package.md#workspace-and-harness-changes).

## Change

- On `amd-9950x-fedora`, in a provisioned feature env with its services up, run the scale script of spec
  [Scale](../spec/starter-package.md#scale) both ways and rerun each, then state the times and the machine in
  `blizzard-mock`'s `fixtures/guide.md`.
- `context/project/hub-data-modes.md`'s seeded-mock-stack mode names `fixture apply`, `reset --env`, and `starter` in
  place of the stubbed `fixture` subgroup.

## Acceptance

- On the reference machine, both ways leave the tenant holding 100,000 chunks, each tied to an issue on the mock forge,
  and the 1,000-apply way spreads them over 1,000 projects.
- On the reference machine, one apply of the 100,000-chunk world to a sqlite store finishes in under ten minutes, its
  rerun in under one minute, and the 1,000 applies of the 100-chunk world in under fifteen minutes. A missed bound is
  filed as a fleet issue against the apply rather than stated as met.
- `fixtures/guide.md` states the three times and the machine they were measured on.
- `hub-data-modes.md` names the three verbs and no stub.
