---
name: key-boundary
depends-on:
  - fleet-session-cli
  - agent-principal
  - events-by-actor
  - epic:access-keys
---

# Keep agents and access keys apart

Joins this epic to `epic:access-keys`, and is the only slice that needs it: an agent may not create a key, a fleet
session uses none, and the events can be narrowed to one. Delivers the key parts of `product:no-reserved-acts`,
`product:work-identity`, and `product:attributed-acts`, under `decision:access-keys/people-create-keys`. Spec
[Environment of a session](../spec.md#environment-of-a-session) and [What agents did](../spec.md#what-agents-did).

## Change

- In a fleet session, `--as-key` naming anything but the session's own token exits 2, `BZ_HUB_KEY` is not read, and
  every key command exits 1, in both CLIs.
- A step token is refused when it creates a key or approves one by code, by `creation_refusal`.
- `actor=key:…` narrows the events to one key's acts, and the key is among the actors. `agents` leaves them out, since a
  person may be typing.

## Acceptance

- An agent whose person is a tenant admin is refused a key, however narrow (`blizzard:component-test-scoped`).
- On a machine with a key installed, a fleet session neither opens nor sends it, and each key command exits 1
  (`blizzard:component-test-scoped`, `fleet-cli:slice`).
- An act made with a key is found under that key, in the feed and the picker, and not under `agents`
  (`blizzard:component-test-scoped`).
