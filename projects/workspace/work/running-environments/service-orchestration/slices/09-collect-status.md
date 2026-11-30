---
name: collect-status
external: github:paul-gross/winter#420
depends-on:
  - ownership
---

# Collecting status across cells

Adds `collect_status` and `Collected` of [provider-contract.md](../spec/provider-contract.md), Status and readiness: the
`status` cells of Fan-out, called concurrently, at most 8 at once, on scoped threads as Threads gives, each call's
diagnostics buffered and replayed in cell order; the `status` column of the calls per cell; and the merge and narrow of
Provider results, where a failed call adds nothing to the document. Delivers the partial-failure bullet of
`product:truthful-service-readiness`, the read-only bullet of `product:precise-service-selection`, the
deterministic-aggregation half of `engineering:service-selection-authority`, and
`engineering:service-observation-boundary` for status: observation computes `Consumer::Observe`, which runs no lookup.
The failed-load cells follow `decision:running-environments/service-orchestration/failed-load-ownership`.

## Change

- `services/observe.rs` holds `collect_status` and `Collected`; `collect_status` takes the caller's `&ProviderIndex`.
  `lib.rs` gains `pub use services::observe::{collect_status, Collected};`, permanent. With no pattern, every scope is
  selected, stopped ones included.
- Calls per cell: no filter is one call `<scope>/*`; one filter is `<scope>/<service>`; two or more are one call
  `<scope>/*`, whose services are then kept only when `<env>/<name>` matches a pattern.
- With two or more providers, the cells come from the index: its `collision` is answered as the error and no `status`
  call is made; a provider whose `declared` failed gets a cell for every selected scope, as on `down`, and
  `collect_status` writes no warning of its own for it, the index having written it.
- `Err(UnknownScope)` of `compute(Observe)` for an env scope makes the calls with the three variables and one warning,
  as `dispatch` does.
- Cells run on `std::thread::scope` threads, at most 8 at once, every thread joined before `collect_status` returns;
  each call off the calling thread gets an `Invocation` whose `Diagnostics` writes to a buffer with the command's `Log`,
  and each buffer is written to the command's `Diagnostics` whole, in cell order, after every cell returned.
- Merge: the documents in cell order; envs in the order first seen; for an env seen again its services are appended and
  `session` and `port_base` are the first non-null; no service is deduplicated.
- `Ran.cells` holds every status call in cell order, `Failed` or `Scope` as Fan-out gives.
- An interrupt pending: no cell not yet started is called, each running call returns, and `interrupted` is true.
- `context/architecture/structure.md` gains the row of `services/observe`, and names `services/` and its children beside
  `bootstrap.rs` as the modules that may start scoped threads, as provider-contract.md, Threads, gives: the status
  cells, at most 8 at once, the Logs follow, one thread per routed provider, and a provider's own follow readers, each
  joined before the action that started it returns.

## Acceptance

- Unit tests over test implementations: `collect_status([])` calls `workspace/*` and each env's `<env>/*`; `alpha/api`
  calls `alpha/api`; `alpha/api alpha/db` calls `alpha/*` once and keeps only `api` and `db` of its answer.
- A unit test: twelve cells whose calls each block until released run at most 8 at once, as a counter in the test
  implementation shows, and every cell is called.
- A unit test: cells that write diagnostics and finish in reverse order leave each cell's lines together, in cell order.
- Unit tests of the merge: two providers answering `alpha` give one `alpha` with both providers' services, docker's
  first, and the first non-null `session`; a failed call adds nothing and is `Failed` in `cells`.
- A unit test: with the interrupt noted while the first 8 cells run, no ninth cell is called and `interrupted` is true.
- Unit tests over two test implementations: both declaring `Env` `api` is `Collision` and no `status` is recorded;
  tmux's `declared` failing writes its one warning, tmux still gets a cell for `alpha`, and its failing call is
  `Failed`.
- A unit test: with `<root>/gamma` a directory the registry does not record, `status gamma` makes the call with
  `WINTER_ENV=gamma` and writes one warning naming `gamma`.
- A unit test over a recording program port: a scope with a command entry starts no program during `collect_status`.
- `cargo dev gate slice` exits 0.
