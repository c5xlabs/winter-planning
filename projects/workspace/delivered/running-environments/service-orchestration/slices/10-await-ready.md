---
name: await-ready
external: github:paul-gross/winter#421
depends-on:
  - collect-status
---

# Polling until the selected services are ready

Adds `ReadyRule`, `await_ready`, and `Readiness` of [provider-contract.md](../spec/provider-contract.md), Status and
readiness and Readiness: `collect_status` polled every 1.0 s until a poll passes the rule or the timeout has elapsed
since the first poll began, at least one poll always run. A poll passes `Health` when every `status` call succeeded,
every service the patterns select from the providers' `declared` is in the merged document, and none is `unhealthy`;
`RunningAndHealth` also requires state `running`. Delivers the wait bullets of `product:truthful-service-readiness` and
the finite budget of `engineering:service-observation-boundary`, under
`decision:running-environments/service-orchestration/readiness-enforcement`, a registered deviation: a missing or
malformed status, or a selected service absent from it, keeps the wait polling.

## Change

- `services/observe.rs` gains the three items; `await_ready` takes the caller's `&ProviderIndex`, read with
  `ReadDeclared::Always`, and every poll reuses it, so no poll reads `declared` again. The selected services are the
  index's, with one active provider too, as `<env>/<service>`, segment-wise against the patterns. `lib.rs`'s
  `services::observe` line gains `ReadyRule`, `await_ready`, and `Readiness`, permanent; `RunningAndHealth` has its
  first non-test reader in `epic:running-environments/resource-provisioning`.
- `healthy` and `unknown` both pass, so a service with no probe is not held.
- `TimedOut` carries the timeout and each still-unhealthy, absent, and, under `RunningAndHealth`, not-running service,
  and each provider whose `status` failed on the last poll.
- An interrupt pending after a poll or a wait between polls answers `Interrupted`, and no later poll is made.
- The clock and the sleep are `ports.host`'s `monotonic` and `sleep`, so a test drives time.
- No provision state is read or written.

## Acceptance

- Unit tests over a test implementation and an in-memory host: a first poll listing every selected service healthy is
  `Ready` after one poll; `unknown` health is `Ready`; one `unhealthy` until the third poll is `Ready` after three.
- Unit tests: a selected service absent from every answer is `TimedOut` naming it in `absent`; a failing `status` call
  is `TimedOut` naming the provider in `failed_status`; `timeout` 0 with a passing first poll is `Ready`.
- A unit test: under `RunningAndHealth`, a healthy `stopped` service is `TimedOut` naming it in `not_running`; under
  `Health` it is `Ready`.
- A unit test: two providers declaring one name answer `Collision` and no poll is made.
- A unit test: successive polls begin 1.0 s apart on the host's clock.
- A unit test: an interrupt noted during a poll is `Interrupted`, and no later poll is recorded.
- `cargo dev gate slice` exits 0.
