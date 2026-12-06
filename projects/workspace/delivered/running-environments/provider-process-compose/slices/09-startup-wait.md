---
name: startup-wait
external: github:paul-gross/winter#489
depends-on:
  - fresh-start
---

# The startup wait of `up`

Adds step 11 of `up`, the Startup wait of [lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md): polling the
selected probed services until each is ready, one fails before ready, or the budget ends. Delivers the startup-waiting
bullet of `product:process-compose-launch` and its part of `product:truthful-service-readiness`, under
`decision:running-environments/service-orchestration/readiness-enforcement`, which leaves an unprobed service to the
common wait.

## Change

- After the last wave, `up` awaits the selected services that declare `[service.health]`; with none it returns `Ok` at
  once.
- Every 500 ms it lists the instance; a failed or malformed list counts as no process seen. An awaited process with
  status `Completed`, `Error`, or `Skipped` is `FailedBeforeReady`, naming every such service sorted, checked before
  readiness. Every awaited process `Ready` is `Ok`.
- At the deadline, `now + budget`, it is `NotReady` naming the budget, every waiting service sorted, `<state>/logs`, and
  `daemon.log`. `PcFailure` gains `FailedBeforeReady` and `NotReady`.

## Acceptance

- Unit tests through `ServiceProvider` with a scripted list over the in-memory host of
  `epic:running-environments/service-orchestration`, its fake clock advanced by `sleep`: `Ready` on the third poll is
  `Ok` after two sleeps; an `Error` process is `FailedBeforeReady` even when another is `Ready`; with budget 2 s and no
  readiness the action is `NotReady` after the poll at or past 2 s; an unprobed selected service is not awaited; a
  failed list is treated as no process and polling goes on.
- `cargo dev gate slice` exits 0.
