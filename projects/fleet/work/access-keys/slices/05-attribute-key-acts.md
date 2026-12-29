---
name: attribute-key-acts
external: github:c5xlabs/winter-fleet#3141
depends-on:
  - present-key
code:
  - blizzard/src/winter_fleet/foundation/platform_tracing/attributes.py::Caller
  - blizzard/src/winter_fleet/hub/api/auth_session.py::granted
---

# Acts and spans that name the key

Records what a key does under its name, its identity, and its person. Delivers `product:acts-name-the-key` on
[access-model's acts](../../access-model/spec/work.md#acts), with the span attributes of [Data](../spec.md#data).

## Change

- An act done with a key has `via: "key"`, the key's id, and its name at the time.
- Its spans carry `blizzard.caller = "key"` and `blizzard.access_key.id`, which join the trace dictionary as additions.
- The chunk's detail on the board and `winter hub chunk acts` show the key, the identity if any, and the person.

## Acceptance

- A chunk requeued through `grok-bot`'s key has an act naming the identity, the key, and the person. The same person's
  requeue by session names only the person (`blizzard:component-test-scoped`).
- The act keeps the key's name after the key ends (`blizzard:component-test-scoped`).
- The chunk's detail renders both acts (`web:unit-test-scoped`), and `winter hub chunk acts` prints them
  (`fleet-cli:slice`).
- The trace dictionary and its goldens match (`blizzard:trace-contract`), and no span carries the key's value
  (`blizzard:component-test-scoped`).

## Out of scope

- Narrowing the events to one key, which is `epic:agent-access`'s.
