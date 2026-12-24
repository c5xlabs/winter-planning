---
name: turn-on-keys
depends-on:
  - redact-keys
  - attribute-key-acts
  - end-key-streams
  - keys-follow-grants
  - prove-key-journey
  - runner-init-key
  - document-keys
---

# Turn keys on

Turns the `access-keys` flag on once the epic is whole (`decision:access-keys/flag`), and states keys in Winter Fleet's
domain model. Completes every `product:` requirement of the epic for an operator. It merges only once a tagged release
carries the flag off, since a flag may not first ship turned on.

## Change

- The flag's `default` becomes `on`, with the change note that names it. The documentation's waiting notes go.
- `blizzard-context`'s tenancy statement gains keys: what one acts as, its tenant, its bound, its end, and who may
  create one.

## Acceptance

- The flip and its note pass together (`blizzard:flag-lifecycle`, `blizzard:change-notes`).
- The on-path tests run at the registry's default, and the off-path tests stay (`blizzard:unit-test-scoped`,
  `blizzard:component-test-scoped`).
- The domain statement is free of technical detail, and its references resolve (`blizzard-context:markdown-lint`,
  `blizzard-context:markdown-format`, `blizzard-context:reference-lint`).
