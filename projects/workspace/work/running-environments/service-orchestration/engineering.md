# Service orchestration engineering requirements

For `epic:running-environments/service-orchestration`.

## What already holds

`engineering:provider-contract` establishes Winter-owned semantics, and `decision:builtin-service-providers` places
every provider in the binary. `engineering:concurrent-state-safety` and `engineering:observability-isolation` govern
authoritative updates and trace-free managed launches.

## Uniform provider behavior (engineering:service-provider-conformance)

One provider interface in the binary governs the docker, process-compose, and tmux providers' activation, refusal,
state, health, catalog, and logs. The dispatch is tested against a test implementation of the interface; each provider
epic's tests establish its own backend's observable behavior, and no provider runs as a separate executable. Serves
`product:provider-binding` and `product:service-declaration-continuity`.

## Non-widening dispatch (engineering:service-selection-authority)

Dispatch preserves scope/service selection and validates ownership before destructive effects; enumeration and
post-observation filters cannot replace pre-mutation target precision. Deterministic aggregation retains incomplete
provider coverage and target outcomes, rather than deriving success solely from valid output fragments. Serves
`product:precise-service-selection`, `product:service-control-outcomes`, and `product:truthful-service-readiness`.

## Independent observation and launch (engineering:service-observation-boundary)

Observation does not run configured value lookups, install dependencies, repair registry identity, or start services.
Launch consumes complete scope computation, and a readiness wait enforces a finite budget. Serves
`product:truthful-service-readiness` and `product:service-control-outcomes`.

## Bounded streaming and cleanup (engineering:service-stream-lifecycle)

Log aggregation bounds buffering and applies cancellation/backpressure to every acquired follower; cleanup preserves the
primary failure while terminating and reaping invocation-owned processes, not managed workloads. Fairness covers every
provider's stream, each provider epic its own streams; timestamp absence remains data, not a parsing success fiction.
Serves `product:aggregate-service-logs`.
