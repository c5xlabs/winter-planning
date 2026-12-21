# Service runtime specification

For `epic:winter-rebrand/service-runtime`.

## System

`product:service-commands`, `engineering:local-ownership`: `winter-fleet hub` and `winter-fleet runner` each host their
daemon and carry every hub or runner host operation below under `decision:winter-rebrand/service-names`.

| Owner                   | Operations                                                                                                                                                                                                                                                          |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Launcher and Rust roles | `winter` dispatches `winter-hub` or `winter-runner`. Bare roles show help. A failed live request ends there. `winter runner start` releases only the local brake.                                                                                                   |
| Hub service             | `init`, `migrate`, `host`, `config check-forges`, `config import-legacy`, `secret rotate-key`. Local configuration validation reuses `HubConfig.read_document` and `HubConfig.load` without binding a listener; expose this read-only check in maintenance tooling. |
| Runner host service     | `init`, `migrate`, `host`, `host --check`, `ingest`, `store reset`, `transcript backfill` and `reship`, `harness status`, `external-usage probe`, `prompt list`, `get`, `diff` and `status`.                                                                        |
| Local harness           | `opencode compatibility`, `drive` and `attend`. `opencode_v2/declaration.py` resolves the installed sibling beside `sys.executable`; the adapter builds the role prefix once for both invocation paths. Missing sibling fails locally.                              |
| Split operations        | For `tick`, membership, `token set`, `prompt install`, `prompt clear` and host record commands, retain each supported stopped-host branch in maintenance tooling. Live branches use the running host. A host-wide tick needs a running host.                        |
| Supervisor              | Compose or systemd owns start, stop and restart. Replace the existing launch target in place, including pre-start and drop-ins. One supervisor per root, one host process for all its runners.                                                                      |

Join `tests/fleet-cli/inventory.py` spellings and role ledgers to `projects/<role>-cli/commands.json` by command **and
mode**. Each excluded leaf, alias and local branch maps to a service invocation or a documented refusal. Stopped-host
writes take the existing store guard. A held `data/host.lock` or ambiguous target refuses the operation. Host
registration and stopped-host membership may still require hub access. `host --check` contacts the hub to verify tokens.
A failed live `prompt install` never falls through to the stopped-host operation.

Include hidden roots and deployment subprocesses. Maintenance tooling retains `dev check-invariants` semantics for one
or both stopped stores, with external DB consent, and separately for live endpoints with existing authentication. Mixed
modes remain invalid; preserve violation details and exit status. This developer diagnostic does not become an agent
command. The updater selects revision probes and downgrade commands by the **image being invoked**, using the recorded
release-to-entry-point map, including the previous release's original executable. An unknown image fails before
migration; never try a second command after a failed write.

## Interfaces

`product:runtime-settings`, `engineering:runtime-contracts`: the settings map pairs each producer with its readers under
`decision:winter-rebrand/runtime-names`. A hub setting takes `WH_` and a runner setting `WR_`, dropping the role word
the prefix already carries; a setting both roles read gets one name under each prefix, and each process reads only its
own role's name.

| Producer → readers                              | Mapping constraint                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| ----------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Compose, units, CLI → bootstrap and loaders     | Map `BZ_HUB_DIR` → `WH_DIR`, `BZ_RUNNER_DIR` → `WR_DIR`, `blizzard-hub.toml` → `winter-hub.toml` and `blizzard-host.toml` → `winter-host.toml` together with init, bind mounts and file writers. Retain runtime roots, ownership, DB paths, `host.sock` and the Compose project name that derives volume names. Keys inside the files keep their names.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| Deployment → hub                                | Map `BZ_HUB_HOST`, `BZ_HUB_PORT`, `BZ_HUB_DB_URL` → `WH_HOST`, `WH_PORT`, `WH_DB_URL` with health probes and migrations; `BZ_HUB_SECRET_KEY` and its `_PREVIOUS` → `WH_SECRET_KEY` and `WH_SECRET_KEY_PREVIOUS`; `BZ_FORGE_*` → `WH_FORGE_*`; default secret variables `BZ_EGRESS_PATH_KEY` → `WH_EGRESS_PATH_KEY`, `BZ_OAUTH_GITHUB_SECRET` → `WH_OAUTH_GITHUB_SECRET`. Map the released `packaging/docker/compose.yaml`'s `BLIZZARD_HUB_IMAGE`, `BLIZZARD_SITE_ADDRESS`, `BLIZZARD_HTTP_PORT` and `BLIZZARD_HTTPS_PORT` → `WH_IMAGE`, `WH_SITE_ADDRESS`, `WH_HTTP_PORT` and `WH_HTTPS_PORT`; Compose interpolates them before any container starts, preferring the new name (`${WH_IMAGE:-${BLIZZARD_HUB_IMAGE:-…}}`), so `packaging/docker/preflight.sh`, which the install and upgrade guides run before every `docker compose up`, resolves each pair from the shell and `.env` as Compose does and rejects a conflict; the daemon never sees them. Preserve external database consent. |
| Deployment → runner host                        | Map `BZ_RUNNER_HOST`, `BZ_RUNNER_PORT`, `BZ_RUNNER_PUBLIC_URL`, `BZ_RUNNER_GATES`, `BZ_RUNNER_PROMPT`, `BZ_RUNNER_ENV_PASSTHROUGH`, `BZ_RUNNER_SESSION_SECRET` → `WR_HOST`, `WR_PORT`, `WR_PUBLIC_URL`, `WR_GATES`, `WR_PROMPT`, `WR_ENV_PASSTHROUGH`, `WR_SESSION_SECRET`; `BZ_TRANSCRIPTS_ROOT` → `WR_TRANSCRIPTS_ROOT`; `BZ_HARNESS_BINARY` → `WR_HARNESS_BINARY`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| Operator → both client implementations          | Map `BZ_HUB_URL` → `WH_URL`, `BZ_HUB_TENANT` → `WH_TENANT` and `BZ_RUNNER_URL` → `WR_URL` with explicit URL and directory selectors. Map `X-Blizzard-Door` → `X-Winter-Door`; the hub accepts both until retirement. Move `blizzard/sessions.json` to `winter/fleet/sessions.json` in the platform config home: read the old file only while the new one is absent and never write it. Preserve the configured hub key minus trailing slashes.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| Service environment → credentials               | Keep host token precedence: `WR_HOST_TOKEN` (was `BZ_HOST_TOKEN`), file `host_token`, directory `.env`. Map `BZ_HOST_SECRET_KEY` and its `_PREVIOUS` → `WR_HOST_SECRET_KEY` and `WR_HOST_SECRET_KEY_PREVIOUS`, and `BZ_HUB_TOKEN_<NAME>` → `WR_HUB_TOKEN_<NAME>`. Retain hub and host sealing key sources, previous generations, signing keys, sealed runner tokens and registration ids.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| Either role → its own diagnostics               | `BZ_LOG_FORMAT` → `WH_LOG_FORMAT` and `WR_LOG_FORMAT`; `BLIZZARD_STRICT_CONFIG` → `WH_STRICT_CONFIG` and `WR_STRICT_CONFIG`; `BLIZZARD_TRACE_DEBUG` and `BLIZZARD_TRACE_SEND_CAP_MS` → `WH_TRACE_*` for the hub client and `WR_TRACE_*` for the runner client.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `harness_shared.py` → worker, hooks and tracing | Map `BLIZZARD_RUNNER_URL` → `WR_WORKER_URL`, kept distinct from the operator's `WR_URL` because its presence marks a leased worker. Map `BLIZZARD_LEASE_ID`, `_LEASE_TOKEN`, `_SESSION_ID`, `_CHUNK_ID`, `_ENV_IDS`, `_ENV_WORKDIRS`, `_TMPDIR`, `_ELICITATION`, `_RUNNER_ASK_CMD`, `_TRACEPARENT` → `WR_LEASE_ID`, `WR_LEASE_TOKEN`, `WR_SESSION_ID`, `WR_CHUNK_ID`, `WR_ENV_IDS`, `WR_ENV_WORKDIRS`, `WR_TMPDIR`, `WR_ELICITATION`, `WR_ASK_CMD`, `WR_TRACEPARENT`. The runner injects both spellings and the clients read both until retirement. Worker-env refusal, the check-env identity filter and takeover's env egress match these enumerated names in both spellings, never the `WR_` prefix that runner settings share. Map `X-Blizzard-Lease-Token` → `X-Winter-Lease-Token` and `X-Blizzard-Tenant` → `X-Winter-Tenant`; servers accept both until retirement. A lease refusal ends the call.                                                                                   |

The deployment repository's own Compose file, installer and updater settings keep their `BLIZZARD_` names under
`decision:winter-rebrand/infra-names` and set the product's `WH_` names when they configure it. Variables read only by
development, test and CI tooling take the prefix of the role they configure with no alias, since no release supports
them; one that configures neither role alone, or that shared code reads in both, keeps its name.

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

## Flows

```text
for each approved old/new pair, before writes, tracing or requests:
  absent both → existing absence rule
  one present → parse with existing reader; malformed is an error
  both present → require same typed value; compare secret bytes exactly
  conflicting or unreadable → fail with source names and paths only, even under a flag override
  duplicate config files → require identical contents; refuse ambiguous write ownership
resolve boot keys: explicit flag > environment > file > default
resolve live keys: stored entry (including explicit unset) > seed if absent > default
```

Use one writable file per root. An upgrade keeps the original file or moves it offline with its owner and mode. Before
fresh init writes the approved name, update the Playwright host harness and mock runtime/fixture readers to resolve both
spellings, reject conflicts and check the actual configured store against the fixture root. In that same change, teach
the image entrypoint to recognize both filenames before scaffolding. Apply image defaults only when neither alias was
supplied. Resolve the health port through the same setting pair as the listener.

```text
new installation → documented first boot; retain existing scaffold-if-absent semantics
managed upgrade → verify the pre-stop inventory, sealed with stopped-store fingerprints after drain
  compare effective mount source, root, backend, database location, revision and expected project/host ids
  match each stopped store to its sealed fingerprint with other writers excluded through migration
  read existing store without creating it; empty/missing/mismatched or unreadable → stop before init or migrate
  on match → explicit migrate, then explicit host against the same pinned mounts; never run default bootstrap
explicit maintenance → bypass container default boot; daemon startup never migrates
```

For SQLite hash the stopped database and any journal or WAL as a set before opening it. For Postgres compare a
deterministic digest over the schema and ordered data in the backup snapshot and the fenced database. Record
fingerprints outside the stores. A stale copy with matching ids and schema fails. Consume this check only for that
migration; normal writes invalidate a content digest. After migration refresh the expected revision before starting the
daemon. Subsequent starts still verify the inventory and mount identities.

For systemd, reload the installed units and inspect effective `ExecStartPre`, `ExecStart`, drop-ins, service user and
root. Reject obsolete executable paths or a second enabled owner. A preflight or migration failure must prevent daemon
launch. Verify the running executable and process count again after restart.

## Data

`product:retirement-guidance`, `engineering:retirement-evidence`: one change-note row per affected released spelling:

```text
surface | previous spelling | replacement and mode | first available release | deprecated in
        | removes-in or postponement | upgrade instruction | supported baseline case
```

Keep both spellings on one implementation. Check supported-only and replacement-only inputs separately against
`contracts/cli`, `contracts/config` and `blizzard-compat`. The release's only new allowances are the `trace` surface
findings of the schema raise, one per supported line in `contracts/compat/allowances.toml`; every other surface passes
without one. Mark deprecated Click and config entries where applicable. Keep migration text out of stdout. Compare
resolved executable paths and settings sources, including service restarts and spawned drivers, with the deprecation
rows. An old spelling in active use blocks retirement. Only a separately authorized breaking release after the published
window may remove a spelling (`engineering:additive-transition`, `decision:winter-rebrand/compatibility`).

Run the prior installation with its own commands. From separate copies, run the candidate once with supported old inputs
and once with replacement-only inputs. In the second leg exclude deprecated binaries from the installation and remove
deprecated file and environment aliases, including inherited settings. Check executable paths and resolved setting
**sources**, including aliases outside the static compatibility export. In both legs the same lease, worker call and
saved session must keep working.
