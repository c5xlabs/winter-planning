---
name: transfer-inventory
---

# Capture project identities and dependent addresses

Use the [transfer records](../spec.md#domain) and [companion map](../spec.md#data) for `product:repository-continuity`,
`product:companion-references`, `engineering:forge-continuity` and `engineering:reference-inventory`. Destinations
follow `decision:winter-rebrand/companion-names`.

## Change

- Document the owner, direct address and required permissions for each repository, registry, extension and work source.
  Separate versioned edits from owner actions.
- Build `blizzard:manual-transfer-rehearsal` with disposable repositories, checkouts and a fixture hub. Compare
  repository ids, refs, released objects, open work and Fleet bindings without recording secrets. Identify unfinished
  deliveries that still depend on old commit origins or merge markers.
- Compare each host's stored workspace records, including retired ones, with seed files and actual clone origins.

## Acceptance

- `blizzard:manual-transfer-rehearsal` detects changed ids, missing history, inaccessible owners, redirect dependence
  and custom remotes. Repeating the inventory writes nothing to the source fleet or checkouts.
