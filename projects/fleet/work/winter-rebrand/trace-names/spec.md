# Trace name specification

For `epic:winter-rebrand/trace-names`.

## Interfaces

`product:trace-names`, `engineering:trace-schema`: trace names change under `decision:winter-rebrand/trace-break`. Every
`blizzard.*` span attribute, resource attribute and instrumentation scope name becomes `winter.fleet.*` with its path
unchanged, for example `blizzard.chunk.id` → `winter.fleet.chunk.id` and `blizzard.cli` → `winter.fleet.cli`, beside
Workspace's `winter.*` names in the same backend. Service names `blizzard-hub`, `blizzard-runner`, `blizzard-chunk`,
`blizzard-worker-program` and `blizzard-claude-code` become `winter-hub`, `winter-runner`, `winter-chunk`,
`winter-worker-program` and `winter-claude-code`, and the clients' `blizzard-cli` becomes `winter-fleet-cli`, leaving
the bare `winter` names to the launcher. Keep the `blizzard-*/v*/` seeds that `foundation/trace_ids.py` derives trace
and span ids from, so a chunk open across the upgrade keeps one trace. Every emitter switches in the release that
removes the old command names, and no span records both spellings. That release raises the trace schema version, now
`winter.fleet.trace.schema_version`, and the instrumentation scope version together. Its upgrade note maps each old name
for saved queries, boards and triggers, and states that services `winter-hub` and `winter-runner` are the daemons
`winter-fleet hub` and `winter-fleet runner` host, not the same-named client executables, whose spans carry
`winter-fleet-cli`. The runner's span receiver is Fleet's only reader of the previous names. From a client of the
previous release it admits the `blizzard.cli` scope and `blizzard.cli.command`, and rewrites both to their
`winter.fleet.*` names before stamping, so the forwarded span carries no `blizzard.` name. Because its stamps no longer
overwrite them, it drops every other sender-set `blizzard.*` attribute from the spans, data points and log records it
forwards. `RESERVED_SERVICE_NAMES` reserves both spellings, and `worker_program_services` refuses either spelling of the
CLI scope.

The release's only new allowances for this change are the `trace` surface findings of the schema raise, one per
supported line in `contracts/compat/allowances.toml`.
