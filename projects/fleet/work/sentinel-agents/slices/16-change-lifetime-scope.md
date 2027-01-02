---
name: change-lifetime-scope
external: github:c5xlabs/winter-fleet#3196
depends-on:
  - take-a-sentinel
---

# Change a lifetime scope safely

Moves a sentinel's queue when its lifetime scope changes, without two conversations in one scope. Delivers the rest of
`product:sentinel-scope`; shaped by `decision:sentinel-agents/scopes`. Spec
[definition.md](../spec/definition.md#domain). Behind the flag.

## Change

- A change of `lifetime_scope` moves queued wakes to the new seats in order, with the spec's rules for interval and
  by-hand wakes.
- Old conversations finish their event and stop with `scope-changed`. No new seat is offered until all have ended.
- A definition that changes it is no longer refused.

## Acceptance

- From tenant to project with a conversation running: it finishes, and only then is a project's seat offered
  (`blizzard:component-test-scoped`).
- Queued events keep their order in both directions, one interval wake at most waits at a seat, and a by-hand wake with
  no project is queued for each project the identity sees (`blizzard:component-test-scoped`).
- What the old seats' conversations and closed wakes recorded is unchanged (`blizzard:component-test-scoped`). Seats
  have no notes until [sentinel-notes](./12-sentinel-notes.md), which proves that the old seats' stay readable.
