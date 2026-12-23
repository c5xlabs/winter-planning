---
name: turn-on-project-access
depends-on:
  - prove-project-wall
  - document-access
---

# Turn project access on

Turns `project-access` on by default, so tenants can define roles and grant them in a project. It completes the rollout
of `product:roles`, `product:area-grants`, and `product:automation-identities` under `decision:access-model/landing`. It
merges only once a tagged release carries the flag off, since a flag may not first ship turned on.

## Change

- The registry's default becomes `on`, and a change note names the flag and what it opens.
- The docs drop their mention of turning it on. The tests of the off path stay until the flag retires.

## Acceptance

- A hub with no flag override serves every role, grant, and identity surface, and one that overrides it off answers as
  before with existing grants in force. Verify with `blizzard:component-test-scoped`.
- The flip carries its note. Verify with `blizzard:flag-lifecycle` and `blizzard:change-notes`.
