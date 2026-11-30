---
name: service-logs-follow
external: github:paul-gross/winter#427
depends-on:
  - service-logs-backlog
  - stream-until
  - collect-status
---

# Following logs across providers

Adds `-f`/`--follow` to `service logs`, as [provider-contract.md](../spec/provider-contract.md), Logs and Threads, give
it: every routed provider's `logs` runs at once on a scoped thread of its own, writing to one bounded queue of 256
records, lines printed in arrival order with no tail re-applied, and a full queue blocking only the provider writing to
it. An interrupt or a closed stdout stops every provider, each ending and reaping the processes it started, and no
observed service is touched. Delivers the follow, fairness, and cleanup bullets of `product:aggregate-service-logs` and
the bounded-buffering and cancellation half of `engineering:service-stream-lifecycle`, under
`decision:running-environments/service-orchestration/log-selection-policy`.

## Change

- The follow runs in `services::logs::logs`, re-exported as `service_logs`, which `service-logs-backlog` adds and which
  takes `DispatchPorts` and the index, so unit tests hand it test implementations; its threads are those the grant of
  `collect-status` covers, `services/` and its children.
- With `--follow`, each routed provider runs on a `std::thread::scope` thread, all joined before the command returns;
  its records and each complete diagnostic line it writes travel over the one queue in order, and the calling thread
  writes the records to stdout and the lines to stderr as it takes them. A partial diagnostic line left when a provider
  returns is written then, with a newline.
- One provider's return does not end its peers; its failure gives one diagnostic naming it and its code, and the exit is
  the first failure's code in the order providers ended.
- The command defers the interrupt for the follow; each provider's `logs` sees it through `Interrupts` and returns, and
  the command ends as `Termination::Interrupted`, exit 130.
- A write to stdout that fails as closed makes the sink answer `Closed` to every provider, which stop as on an
  interrupt; the command ends as `Termination::BrokenPipe`.
- The time filter and render of `service-logs-backlog` apply per record.
- `crates/core/topics/service/logs.md` gains `--follow`: lines in arrival order across providers, the tail not
  re-applied, and one provider's end not ending the others.

## Acceptance

- Unit tests over two test implementations: a quiet provider writing one record a second and a busy one writing 10,000
  both reach stdout, and each of the quiet one's records is printed before the busy one has ended.
- A unit test: a provider that blocks on a full queue does not stop the other provider's records from being printed.
- A unit test: one provider returning with code 3 leaves the other following; after the interrupt, the exit is 130.
- A unit test: with a sink whose stdout write fails as closed, every provider is told to stop, every thread is joined,
  and the ending is `BrokenPipe`.
- A component test, under testing.md's exception for `stream_until`'s stop kill: a follower that runs `sleep 60 > fifo`
  through `stream_until`, stopped by an interrupt noted during the follow, leaves no writer of the test's FIFO, which
  then reads end of file.
- The topic tests pass, with `winter-workspace service logs alpha/api --follow` in `service/logs` parsing to a command.
- `cargo dev gate slice` exits 0.
