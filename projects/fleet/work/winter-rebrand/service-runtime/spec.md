# Service runtime specification

For `epic:winter-rebrand/service-runtime`.

## System

`product:service-commands`, `engineering:local-ownership`: bind the existing role groups in `cli/entry.py` to service
entry points. `winter-hubd` and `winter-runnerd` are provisional under `decision:winter-rebrand/service-names`. The
table names operations, independent of whether maintenance gets a separate executable.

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

`product:runtime-settings`, `engineering:runtime-contracts`: the settings map pairs each producer with its readers.
`winter-hub.toml`, `winter-host.toml` and `WINTER_FLEET_*` are candidates under `decision:winter-rebrand/runtime-names`,
not a prefix substitution rule.

| Producer → readers                              | Mapping constraint                                                                                                                                                                                                                                  |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Compose, units, CLI → bootstrap and loaders     | Map `BZ_HUB_DIR`, `BZ_RUNNER_DIR`, `blizzard-hub.toml` and `blizzard-host.toml` together with init, bind mounts and file writers. Retain runtime roots, ownership, DB paths and `host.sock`.                                                        |
| Deployment → hub                                | Map `BZ_HUB_HOST`, `BZ_HUB_PORT`, `BZ_HUB_DB_URL` with health probes and migrations. Distinguish image selection from daemon settings. Preserve external database consent.                                                                          |
| Operator → both client implementations          | Map `BZ_HUB_URL`, `BZ_RUNNER_URL` with explicit URL and directory selectors. Preserve `blizzard/sessions.json` in the platform config home and the configured hub key minus trailing slashes.                                                       |
| Service environment → credentials               | Keep host token precedence: `BZ_HOST_TOKEN`, file `host_token`, directory `.env`. Retain hub and host sealing key sources, previous generations, signing keys, sealed runner tokens and registration ids.                                           |
| `harness_shared.py` → worker, hooks and tracing | Keep `BLIZZARD_RUNNER_URL`, `BLIZZARD_LEASE_ID`, `BLIZZARD_LEASE_TOKEN`, session, chunk, elicitation and `BLIZZARD_TRACEPARENT` inputs. Preserve `X-Blizzard-Lease-Token`, `X-Blizzard-Tenant` and trace attributes. A lease refusal ends the call. |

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
`contracts/cli`, `contracts/config` and `blizzard-compat`. Mark deprecated Click and config entries where applicable.
Keep migration text out of stdout. Compare resolved executable paths and settings sources, including service restarts
and spawned drivers, with the deprecation rows. An old spelling in active use blocks retirement. Only a separately
authorized breaking release after the published window may remove a spelling (`engineering:additive-transition`,
`decision:winter-rebrand/compatibility`).

Run the prior installation with its own commands. From separate copies, run the candidate once with supported old inputs
and once with replacement-only inputs. In the second leg exclude deprecated binaries from the installation and remove
deprecated file and environment aliases, including inherited settings. Check executable paths and resolved setting
**sources**, including aliases outside the static compatibility export. Preserve deliberately unchanged worker and
session contracts in both legs.
