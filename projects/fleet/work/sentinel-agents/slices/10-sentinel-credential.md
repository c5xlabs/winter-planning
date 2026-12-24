---
name: sentinel-credential
depends-on:
  - hand-over-wakes
---

# A credential tied to the lease

Gives a conversation a hub credential that works only while its runner holds the sentinel and a wake is in hand.
Delivers `product:acts-within-access`, the credential half of `engineering:sentinel-lease`, and the refusals of
`product:exclusive-role`; shaped by `decision:sentinel-agents/access-decides`. Spec
[wakes.md](../spec/wakes.md#runner-and-hub) and [definition.md](../spec/definition.md#domain). Behind the flag.

## Change

- `take` issues the conversation's `wfw_` token. It resolves to the sentinel's person through its identity, with the
  reach settled when the wake was offered.
- The token answers 401 `step-ended` before `started`, after the close, a minute past the limit, and once the lease is
  lost.
- Acts carry `via: "sentinel"`, the wake, and the name, and the events filter takes `sentinel:`. `agents` includes them,
  and the picker and `winter hub events --actor` list the sentinels.
- Adds the `sentinel_itself()` gate, for a conversation's token alone.

## Acceptance

- With `garden:triage` in `winter` the token accepts a proposal there, and the chunk made shows the sentinel's person;
  without that verb it is refused (`blizzard:component-test-scoped`).
- With `question:answer` the token answers a worker's question; a project sentinel woken in `winter` whose identity
  reaches the tenant changes something in `blizzard` (`blizzard:component-test-scoped`).
- The token is refused before `started`, after `closed`, after the limit, and as soon as the lease is lost, while what
  it did before stands (`blizzard:component-test-scoped`).
- Widening the identity after the wake was offered gives that wake nothing more (`blizzard:component-test-scoped`).
- `actor=sentinel:…` lists that sentinel's acts and no others, and `agents` includes them
  (`blizzard:component-test-scoped`).
