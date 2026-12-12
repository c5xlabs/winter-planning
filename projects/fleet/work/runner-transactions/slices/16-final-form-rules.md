---
name: final-form-rules
depends-on:
  - lease-unit
  - epoch-fence
  - local-brakes
  - settings-apply
  - admission-and-retire
  - transfer-and-removal
  - transcript-segments
  - served-projects-and-usage-attempt
external: github:paul-gross/blizzard#2755
---

# Final-form rules

Names the runner in the write rules without exception and lands the gates that hold it there. Delivers
`engineering:final-form-rules`, `product:one-way-to-write`, and the remaining acceptance of
`engineering:one-write-entry` and `engineering:adapters-stay-apart`; shaped by
`decision:runner-transactions/in-process-exclusions` for the runner's wording of `bzh:store-exclusive-write`. Spec
[gates.md](../spec/gates.md).

## Change

- In blizzard-context, the six rules in the spec's rules table take their final form; `bzh:host-stores-confined` admits
  the external-usage attempt, the transfer copy, and the removal.
- In blizzard, each runner table names its owning area in `info["owner"]`, each adapter module its `AREA`, and the three
  guard tests in the spec's gates table are added.

## Acceptance

- Each new guard fails on a planted breach and passes on the tree: no `*_locked` store or port method and no type the
  spec removes remains, no adapter writes another area's table, and none takes another repository's port
  (`blizzard:unit-test`).
- The blizzard-context references and registry resolve with the edited rules (`blizzard-context:reference-lint`,
  `blizzard-context:registry-drift`).
