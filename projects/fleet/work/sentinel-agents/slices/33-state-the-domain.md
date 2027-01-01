---
name: state-the-domain
external: github:c5xlabs/winter-fleet#3205
depends-on:
  - take-up-sentinels
  - sentinel-notes
  - change-lifetime-scope
---

# Sentinels in Winter Fleet's own rules

Adds sentinels to the domain model that agents building Winter Fleet work from. Serves `product:exclusive-role` and
`product:sentinel-tools`. Sources [definition.md](../spec/definition.md) and [wakes.md](../spec/wakes.md).

## Change

- `blizzard-context` gains a domain page on sentinels: the seat, the wake's life, notes, reports, and what a sentinel
  may never do, with its row in the domain hub and its scope in the domain-conformance axis.
- The rules on leases and credentials point to the named lease for anything new that needs one holder.

## Acceptance

- The page, hub, and scope agree and every link resolves (`blizzard-context:markdown-format`,
  `blizzard-context:markdown-lint`, `blizzard-context:reference-lint`, `blizzard-context:registry-drift`).
- Someone with only this context says which of two runners may act, and what becomes of an event cut short
  (`blizzard-context:manual-cold-eval`).
