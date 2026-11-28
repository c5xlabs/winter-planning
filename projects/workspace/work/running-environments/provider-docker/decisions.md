# Docker provider decisions

## Corrections to the reference (decision:running-environments/provider-docker/reference-corrections)

**Decider:** product owner

The provider departs from the reference wherever a requirement of this epic demands it; each item below is marked as a
registered deviation in the spec.

Configuration:

- One compose file named for both scopes is refused at load (`product:docker-compose-scopes`).
- A key the configuration does not define, top-level or in a `[[service]]` table, is named in a warning at load instead
  of being ignored silently (`engineering:docker-declaration-conformance`).

Backend calls:

- `restart` and `logs` find containers by compose labels and run `docker restart` and `docker logs`, so no compose file
  is interpolated and no launch-time value is demanded; a container recreated during `--follow` is not followed
  (`product:docker-port-values`).

Restart and logs selection:

- A wildcard scope in any `restart` or `logs` pattern refuses the whole call before an effect
  (`product:docker-targeted-lifecycle`, `product:docker-health-and-logs`).
- A signal-ended `restart` or `logs` call counts as code 256 − n, never as success (`product:service-control-outcomes`).

Observation:

- `compose ps` output that cannot be parsed is a failed observation, not an empty list
  (`product:docker-health-and-logs`).
- `status` fails on a `ps` failure, `NoPrefix`, or `NoComposeFile` instead of answering a stopped or empty document with
  exit 0 (`product:docker-health-and-logs`, `engineering:docker-native-control`).
- `logs --follow` reads every selected container at once, fairly, instead of one service at a time
  (`product:docker-health-and-logs`).

## Project ownership (decision:running-environments/provider-docker/project-ownership)

**Decider:** product owner

A container is this workspace's only when its `com.docker.compose.project.config_files` label names this workspace's
cleaned compose file for the scope; a project name alone proves nothing, because two workspaces with the same
`service_prefix` and env name share it. A project holding a container with another file is foreign: every action refuses
it before any effect and names how to remove its containers by hand. Containers created under the old extension
configuration directory are therefore foreign, and the owner accepts removing them by hand.

## Service declaration support (decision:running-environments/provider-docker/service-declaration-support)

**Decider:** product owner

Declared services are the supported set: only they are selected, routed, restarted, read, and covered by the startup
gate. A service the compose file runs but configuration does not declare is still reported by status, with a warning
naming it. Status reports every replica of a service as its own entry, not only the first.

## Readiness coverage (decision:running-environments/provider-docker/readiness-coverage)

**Decider:** product owner

The native startup gate waits for the caller's `--timeout` budget and covers every selected declared service with all
its replicas; a selected service with no container is not ready. Services that compose starts only as dependencies are
not covered, and the gate's note says so. `WSD_UP_TIMEOUT` is no longer read, so one budget governs the gate and the
wait; `WSD_UP_POLL_INTERVAL` still sets the poll interval.

## Port assignment (decision:running-environments/provider-docker/port-assignment)

**Decider:** product owner

Feature services keep the declaration-order offsets from the feature port base, so reordering them moves their ports.
Loading the configuration refuses a feature service whose uppercase name is not `[A-Z0-9_]+`, two whose uppercase names
collide, and any feature service at a position at or past the workspace's `ports_per_env`, so no substitution leaves the
scope's band.
