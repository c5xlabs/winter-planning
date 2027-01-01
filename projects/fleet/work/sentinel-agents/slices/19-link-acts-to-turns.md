---
name: link-acts-to-turns
external: github:c5xlabs/winter-fleet#3197
depends-on:
  - sentinel-credential
---

# From an act to the turn that made it

Ties what a sentinel changed to the turn that changed it. Delivers that bullet of `product:every-turn-recorded` and
`product:manage-sentinels` on the hub. Spec [runner.md](../spec/runner.md#the-cli-inside-it) and
[surfaces.md](../spec/surfaces.md#http). The events filter is agent-access's (`decision:epics-build-on-parts`). Behind
the flag.

## Change

- `acts` gains `call_id`, written from `X-Winter-Call` on a request made with a conversation's credential and ignored on
  any other.
- Stored turns list the call ids they made. A conversation's wakes list their acts, and an act with a call id names its
  conversation and turn.
- The events filter takes `sentinel:`. `agents` includes a sentinel's acts, and the picker and
  `winter hub events --actor` list the sentinels.

## Acceptance

- An act made in a call is found from its turn, and the turn from the act (`blizzard:component-test-scoped`).
- An act whose turn never arrived still names its conversation (`blizzard:component-test-scoped`).
- The header from a person's session or a key is not stored (`blizzard:component-test-scoped`).
- The column is an addition that migrates down (`blizzard:store-contract`, `blizzard:compat`).
- `actor=sentinel:…` lists that sentinel's acts and no others, and `agents` includes them
  (`blizzard:component-test-scoped`).
