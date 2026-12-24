---
name: access-spans
external: github:c5xlabs/winter-fleet#3015
depends-on:
  - one-gate
code:
  - blizzard/src/winter_fleet/foundation/platform_tracing/attributes.py::Caller
---

# What the check decided, on the span

Stamps each gated request's span with what `Access` decided. It delivers `engineering:caller-on-spans` from
[reach.md](../spec/reach.md) §Spans. No span names the person.

## Change

- `blizzard.verb`, `blizzard.allowed`, and, for a caller with an identity, `blizzard.automation_identity` join
  `blizzard.caller`, all written by `Access`, which a runner's or host's own request never passes, under whichever
  prefix the trace dictionary has when this lands.
- The trace dictionary and the tracing page describe them.

## Acceptance

- An allowed request, a 403, and a record hidden from the caller each carry the verb and the right `blizzard.allowed`;
  no attribute holds a user id or name. Verify with `blizzard:component-test-scoped`.
- The trace dictionary and the change note are current and the additions keep the dictionary's version. Verify with
  `blizzard:trace-contract`, `blizzard:compat`, and `blizzard:change-notes`.
