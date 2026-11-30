---
name: logs-follow
external: github:paul-gross/winter#476
depends-on:
  - logs-backlog
---

# Following every selected container at once

Adds the follow of [observation-and-logs.md](../spec/observation-and-logs.md), Logs: with `--follow`, every reader runs
at once on its own scoped thread and sends records into one channel bounded at 256 records, which the calling thread
writes in arrival order; on stop every reader is killed and reaped and every thread joined before `logs` returns, and no
container is signalled, since a reader's child is a docker CLI client. Replaces the reference's one-service-at-a-time
follow, a registered deviation under `decision:running-environments/provider-docker/reference-corrections`. Delivers the
fairness and cancellation bullets of `product:docker-health-and-logs` and the fairness, interruption, and
follower-cleanup semantics of `engineering:docker-observation-coverage`, under the Threads of
[provider-contract.md](../../service-orchestration/spec/provider-contract.md).

## Change

- With `options.follow`, each reader passes `--follow` and runs on a thread of `std::thread::scope`, sending its records
  and its complete diagnostic lines, in order, into one channel bounded at 256 records; the calling thread alone holds
  the sink and `call.diagnostics` and writes what it receives in arrival order.
- No `context/architecture/structure.md` change: the scoped-thread grant of `services/` and its children
  (provider-contract.md, Threads) covers the follow readers.
- On stop, the calling thread first drops the receiver, so a reader blocked on a full channel gets a send error, polls
  its stop, and is killed and reaped like the rest; every thread is joined before `logs` returns.
- A reader that ends by itself ends only its own stream. The reader set is fixed when the call begins, so a container
  recreated during the follow is not followed.

## Acceptance

- Unit tests over a fake program port: of two readers, one writing lines without end and one writing one line, the quiet
  reader's line is delivered while the busy one still runs, after at most 256 of the busy one's; no fake reads a clock
  or sleeps, and any pacing a fake needs uses the in-memory `ProviderHost`'s clock.
- A unit test: after an interrupt noted during the follow, every fake child has been stopped and reaped, and every
  reader thread joined, before `logs` returns.
- A unit test: a sink answering `Closed` stops every reader the same way, a reader blocked on the full channel included.
- A unit test: one reader ending by itself leaves the other's records flowing, and the exit carries only non-zero codes.
- `cargo dev gate slice` exits 0.
