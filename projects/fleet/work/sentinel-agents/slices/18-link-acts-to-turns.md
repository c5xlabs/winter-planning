---
name: link-acts-to-turns
depends-on:
  - sentinel-credential
  - record-turns
---

# From an act to the turn that made it

Ties what a sentinel changed to the turn that changed it. Delivers that bullet of `product:every-turn-recorded` and
`product:manage-sentinels` on the hub. Spec [runner.md](../spec/runner.md#the-cli-inside-it) and
[surfaces.md](../spec/surfaces.md#http). Behind the flag.

## Change

- `acts` gains `call_id`, written from `X-Blizzard-Call` on a request made with a conversation's credential and ignored
  on any other.
- Stored turns list the call ids they made. A conversation's wakes list their acts, and an act with a call id names its
  conversation and turn.

## Acceptance

- An act made in a call is found from its turn, and the turn from the act (`blizzard:component-test-scoped`).
- An act whose turn never arrived still names its conversation (`blizzard:component-test-scoped`).
- The header from a person's session or a key is not stored (`blizzard:component-test-scoped`).
- The column is an addition that migrates down (`blizzard:store-contract`, `blizzard:compat`).
