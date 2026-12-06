---
name: runners-kind
external: github:paul-gross/blizzard#2599
depends-on:
  - shell-people
  - hub-offline-cutoff
code:
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/runner_registration_seed.py::compose_runner_registration
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/runner_subscription_seed.py::compose_declared_roster
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/runner_subscription_seed.py::compose_subscription_sample
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/runner_subscription_seed.py::compose_subscription_miss
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/runner_pause_seed.py::compose_runner_pause
---

# The runners kind

Builds the runners kind: its models' writes and step-3 checks in spec [Domain](../spec/fixture-format.md#domain), and
[Presence](../spec/fixture-format.md#presence). It delivers the fixture side of `product:runner-presence` and serves
`product:fixture-modules` and `product:fixture-reconcile`. It reads the env's `runner_offline_after_seconds`, which
`hub-offline-cutoff` adds (`engineering:offline-cutoff-setting`), and writes through `shell-people`'s store writer; a
brake's `by` names a person.

## Change

- Hosts and runners are written to the hub store in batches, and one the env holds is compared like any other record. An
  online one has `last_seen_at` and `registered_at` at the apply instant; an offline one has `last_seen_at` at `-8h`
  unless `last_seen` says otherwise; a never-connected one has both null and no token. Every registered one carries the
  `token_hash` of a token that is never issued.
- Each runner's capabilities, gates, version and version refusal, declining levers, fleet pause, local pause, and
  retirement are written as declared.
- A hosted runner takes its host, one subscription of the host's roster, its bindings, and its agent count; a host-less
  runner takes its own roster (absent or declared empty), its projects, and its own usage samples and misses. A host's
  samples and misses are the ones its hosted runners read.
- The runners API reports each runner's declared roster as `declared_subscriptions`, so an empty roster and an absent
  one read differently ([Presence](../spec/fixture-format.md#presence)).
- Step 3 refuses a hosted runner setting a host-less field and the reverse, a subscription outside its holder's roster,
  a binding to a workspace its host does not declare, and an offline `last_seen` no older than the env's cutoff, read
  through `GET /api/admin/settings`.

## Acceptance

- A runners fixture with one runner in each presence and brake reads back through the runner and host lists as declared,
  with the host's two runners under it (`blizzard-mock:e2e`).
- A runner declared online has `last_seen_at` and `registered_at` at the apply instant, and one declared offline reads
  offline at once; how long online lasts is `hub-offline-cutoff`'s window, proven there.
- An offline runner whose `last_seen` is younger than the cutoff, a hosted runner naming a subscription outside its
  host's roster, and a host-less runner setting `bindings` are each refused at their line before any write.
- A runner with a declared empty roster and one with none read differently through the runners API: its
  `declared_subscriptions` is `[]` for the first and `null` for the second.
- A runner the env holds, declared with a different presence or brake, is reported unreconciled naming that field, and
  nothing is written for it.
- A second apply writes nothing; writing N runners takes one insert per table per batch, read by the round-trip counter
  (`blizzard-mock:unit-test-scoped`).
