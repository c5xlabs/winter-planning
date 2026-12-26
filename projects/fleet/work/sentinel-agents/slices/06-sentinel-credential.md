---
name: sentinel-credential
external: github:c5xlabs/winter-fleet#3102
depends-on:
  - take-a-sentinel
code:
  - blizzard/src/winter_fleet/hub/store/schema.py::transcript_segments
  - blizzard/src/winter_fleet/hub/auth/reach.py::Via
---

# Its credential, and its record on the hub

Gives a conversation a hub credential that works only while its runner holds the sentinel and a wake is in hand, and
stores its turns as they arrive. Delivers `product:acts-within-access`, the credential half of
`engineering:sentinel-lease`, the refusals of `product:exclusive-role`, and the hub half of `engineering:turns-streamed`
and `product:every-turn-recorded`; shaped by `decision:sentinel-agents/access-decides`. Spec
[The credential](../spec/wakes.md#the-credential) and [surfaces.md](../spec/surfaces.md#http). It lands after every read
and reordering keeps to a project, as `decision:access-model/landing` asks. Behind the flag.

## Change

- `take` issues the conversation's `wfw_` token. It resolves to the sentinel's person through its identity, with the
  reach settled when the wake was offered.
- The token answers 401 `step-ended` before `started`, after the close, a minute past the limit, and once the lease is
  lost.
- Adds the `sentinel_itself()` gate, for a conversation's token alone.
- `Sentinel` joins the kinds of `via`: acts carry the wake and the sentinel's name, its identity, and its person.
- A `wfw_` bearer is resolved before `auth.mode` and the cookie are read, so a sentinel is never taken for the operator.
  It holds no hub permission and acts in its own tenant alone.
- Adds `sentinel_turns` with the caps of `transcript_segments`, and `/turns`, taken by sequence number for a day after
  the conversation ends.
- Adds the conversation list, the running one included, with search over the turns' text, and the read of one
  conversation with its wakes and turns, each judged by the conversation's own area.
- A conversation whose runner was lost says it may be incomplete.
- `winter hub sentinel conversation` gains `list` and `show`; `show --follow` prints turns as they arrive.
- The mock hub and runner gain the call and the token.

## Acceptance

- With `garden:triage` in `winter` the token accepts a proposal there, and the chunk made shows the sentinel's person;
  without that verb it is refused (`blizzard:component-test-scoped`).
- A project sentinel woken in `winter` whose identity reaches the tenant changes something in `blizzard`
  (`blizzard:component-test-scoped`).
- The token is refused before `started`, after `closed`, after the limit, and as soon as the lease is lost, while what
  it did before stands (`blizzard:component-test-scoped`).
- Widening the identity after the wake was offered gives that wake nothing more (`blizzard:component-test-scoped`).
- For an identity in `winter` alone, `blizzard` answers as a project that does not exist, and an act there is refused
  (`blizzard:component-test-scoped`).
- The token cannot give its own identity, or its own sentinel's definition, more than it holds, and is refused by every
  hub-level route and in every other tenant (`blizzard:component-test-scoped`).
- With sign-in off the token is the sentinel, narrowed by its identity, and never the operator
  (`blizzard:component-test-scoped`).
- An act names the sentinel, its identity, the wake, and the person (`blizzard:component-test-scoped`).
- The database, the logs, and the contract examples never hold the token itself (`blizzard:component-test-scoped`).
- Turns sent twice or out of order are kept once and read in order, and those arriving after the end are accepted for a
  day and then refused (`blizzard:component-test-scoped`).
- A contributor reads a conversation; a member granted only `winter` reads one whose area is `winter` and gets 404 for a
  wider one (`blizzard:component-test-scoped`).
- A sentinel finds an earlier conversation of its own by a word said in it, and none outside its identity's present area
  (`blizzard:component-test-scoped`).
- The mock agrees (`blizzard-mock:unit-test-scoped`).
- The two commands print what the routes answer, and exit 1 with the flag off (`fleet-cli:slice`).
- The contracts regenerate as additions (`blizzard:openapi-drift`, `blizzard:store-contract`, `web:client-drift`,
  `blizzard:compat`).

## Out of scope

- Sending the turns: `take-up-sentinels`.
- Narrowing the events to a sentinel, and tying an act to its turn: `link-acts-to-turns`.
- Marking a compaction: `work-through-the-queue`.
