# Service orchestration decisions

## Landing a provider (decision:running-environments/service-orchestration/provider-landing)

**Decider:** engineering

A provider epic lands its provider type and `ServiceProvider` impl, with `env_state` whole, in its first slice; an
action whose slice has not landed answers `ProviderFailure { exit: 1 }` naming the action, and an unbuilt `doctor`
answers no check; each later slice wires the method it builds; and the closing slice adds the provider's `builtin()`
entry and its end-to-end tests. A slice adds only the items, fields, and variants its own code reads or constructs, or
that it re-exports. An item whose first non-test reader lands in a later slice is `pub` and re-exported by name from
`lib.rs`, permanently, with the types and fields it exposes `pub` too; a re-exported name carries its backend's prefix,
`docker_`/`Docker`, `pc_`/`Pc`, or `tmux_`/`Tmux`, and the shared `[[service]]` items `decl_`/`Decl`. This keeps every
slice's code reached through the trait or a re-export, so the gate finds nothing unused without an `allow`
(`context/standards/rust.md` of `winter-workspace`), and no workspace activates a half-built provider, rather than
landing each provider whole in one change.

## Landing the service surface (decision:running-environments/service-orchestration/direct-landing)

**Decider:** engineering

This epic's changes land directly, slice by slice, with no flag and no expand-and-contract: `winter-workspace` declares
no breaking-change policy, and the binary has no user or caller outside its own tests and recorded scenarios, since it
is never installed (its `AGENTS.md`, Standing rules) and no release exists before
`epic:rust-adoption/workspace-release`. So removing `--service-orchestrator`, the `ext` group, and `[capabilities]`
breaks no one, and a `service` command may land before any provider gives it work; each slice keeps every recorded
scenario passing, or records the deviation that changes one.

## Fan-out diagnostics (decision:running-environments/service-orchestration/fan-out-diagnostics)

**Decider:** product owner

A failed provider call in `service up`, `down`, or `status` gets one diagnostic naming the provider, the target, and the
code, and an `up` ended by a failure gets one more listing the calls not made; both go to stderr only, and exit codes
are unchanged. The reference returned only the exit code (`service_fan_out_service.py`, `service_reporter.py`); the
owner keeps the diagnostics so a person can see which call failed and what was left unattempted.

## Provider checks in doctor (decision:running-environments/service-orchestration/doctor-provider-sources)

**Decider:** product owner

`winter doctor` labels each provider's checks `service-<backend>`, the configuration directory a person edits, and adds
a failing `configuration` check when a provider's configuration cannot be loaded. When no provider is active, one
`services` check warns so, keeping an absent provider distinguishable from a healthy one. The reference labelled checks
with the removed extensions' prefixes and reported the services slot through a `capabilities` probe.

## Provider load failure and coverage (decision:running-environments/service-orchestration/failed-load-ownership)

**Decider:** product owner

With two or more providers active, a provider whose configuration cannot be loaded is warned about, owns no service, and
still gets a cell for every selected scope on `service down` and `service status`, so its load failure is that call's
failure, both commands exit non-zero, and `ws destroy` keeps its runtime state. An unreadable configuration never reads
as stopped. The reference tool gave such a provider no cell, so `status` exited 0 without its services and `down` never
reached it.

## Override removal (decision:running-environments/service-orchestration/override-removal)

**Decider:** product owner

This epic removes the `--service-orchestrator` root option and the `WINTER_SERVICE_ORCHESTRATOR` variable that the
delivered binary accepts, along with the root option value that carries them, because
`decision:builtin-service-providers` leaves nothing for them to select. After it, the option is a usage error like any
unknown root option and the variable is ignored.

## Readiness enforcement (decision:running-environments/service-orchestration/readiness-enforcement)

**Decider:** product owner and engineering

`service up --wait` passes only when every called provider returns a parseable status that lists every selected service
and none reports `unhealthy`; `unknown` health still passes, so a service with no probe is not held. A missing or
malformed status, or a selected service absent from it, keeps the wait polling until the timeout, unlike the reference
tool, which passes it, because a status nobody could read is no evidence of readiness. No provision state is recorded,
and nothing gates `service up` on an earlier `provision`.

## Provider activation (decision:running-environments/service-orchestration/provider-activation)

**Decider:** product owner and engineering

Active providers are called in the fixed order docker, process-compose, tmux, so container infrastructure starts before
the processes that use it, and the old layout is refused with a message naming the new path rather than ignored. This
replaces the reference tool's `[capabilities]` binding, which `decision:builtin-service-providers` removes.

## Log selection policy (decision:running-environments/service-orchestration/log-selection-policy)

**Decider:** product owner and engineering

Logs follow the reference tool: without `--follow`, providers are read one after another and one tail limit applies to
the combined lines; with `--follow`, lines are merged in arrival order with no backlog re-ordering. Time filters apply
only to lines that carry a timestamp.
