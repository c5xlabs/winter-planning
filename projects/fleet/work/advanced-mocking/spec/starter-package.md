# Starter package

The fixtures `blizzard-mock-data starter` applies, the env shell every `service up` applies, and the workspace and
harness changes that go with them (product:starter-world, product:scenario-retirement).

```text
blizzard-mock-data starter --env <name>    # run by hand or by a check, never by `winter provision`
  1. reset --env <name>                    # exit 2 unless the env's hub, forge, and runner are up; applies the env shell
  2. fixture apply <blizzard-mock>/fixtures/starter/ --env <name>
                                           # exit codes are the reset's, then the apply's
```

## System

| File                                                               | Kind      | Holds                                                                                                                                   |
| ------------------------------------------------------------------ | --------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| [`env/shell.yaml`](../assets/env/shell.yaml)                       | shell     | The env shell: the mock forge, its secret and credential, and the `toy-api` and `toy-web` sources and repositories, linked to `default` |
| [`shell.yaml`](../assets/starter/shell.yaml)                       | shell     | The `billing` source, repository, and project; urgencies; three people and an invitation                                                |
| [`codebase-billing.yaml`](../assets/starter/codebase-billing.yaml) | codebase  | `billing-service` and four commits of history                                                                                           |
| [`backlog.yaml`](../assets/starter/backlog.yaml)                   | backlog   | Labels, 25 issues, a hub-authored work item                                                                                             |
| [`backlog-billing.yaml`](../assets/starter/backlog-billing.yaml)   | backlog   | The `billing-service` labels and its 2 issues, after `codebase-billing.yaml`                                                            |
| [`graphs.yaml`](../assets/starter/graphs.yaml)                     | graphs    | `review-gated`, with a human gate, and `overflow`, beside the packaged `bas-dwf` and `garden-routine`                                   |
| [`gardening.yaml`](../assets/starter/gardening.yaml)               | gardening | Scopes, two routines, a weekly cadence; proposals in every closure                                                                      |
| [`runners.yaml`](../assets/starter/runners.yaml)                   | runners   | A host with two hosted runners, and six host-less runners, in every presence and brake                                                  |
| [`activity.yaml`](../assets/starter/activity.yaml)                 | activity  | Twenty-one chunks across all nine statuses; the event log                                                                               |

| Path in `blizzard-mock`   | Holds                                                                                                |
| ------------------------- | ---------------------------------------------------------------------------------------------------- |
| `fixtures/env/shell.yaml` | The env shell, moved from this epic's `assets/env/`                                                  |
| `fixtures/starter/`       | The starter files above, moved from this epic's `assets/starter/`                                    |
| `fixtures/schema.json`    | The JSON Schema `fixture schema` prints                                                              |
| `fixtures/guide.md`       | The guide to writing fixtures, and how long the largest world takes to build (product:fixture-scale) |
| `fixtures/scale/`         | A 100-chunk world and the script that builds the largest world from it (see Scale)                   |

The env shell holds the records `hub-host.sh` declares today, in the version-3 document, plus a `landing_order`, so a
chunk across both toy repositories lands `toy-api` first; it adopts `default` and leaves its name as the hub made it
(decision:advanced-mocking/env-shell-on-up). The starter's `shell.yaml` names the env shell's forge and credential
without declaring them, and adopts the tenant's `standard` urgency, renaming it Normal.

```sh
# .winter/config/winter-service-process-compose/hub-host.sh, once the hub answers /api/health. It no longer writes
# forge-records.yaml, creates the mock-forge secret, or runs `config apply`: the env shell owns those records. Neither
# command can take the hub down: each failure is logged, as a failed forge seed is today, and the hub keeps serving.
mock_data="$(cd ../blizzard-mock && pwd)/.venv/bin/blizzard-mock-data"
"$mock_data" fixture apply ../blizzard-mock/fixtures/env/shell.yaml --env "$WINTER_ENV" \
  || echo "hub-host: env shell apply exited $?; its report names what it did not apply" >&2
curl -sf -X PATCH "${BZ_HUB_URL}/api/admin/settings" -H 'Content-Type: application/json' \
  -d '{"set": {"runner_offline_after_seconds": 14400}}' >/dev/null \
  || echo "hub-host: offline cutoff not set" >&2             # engineering:offline-cutoff-setting
```

An apply exits 3 when it reports an unreconciled record, which on an `up` means someone edited an env shell record
through the product; the script logs it and goes on. On an env brought up before this change, the hub already holds the
env shell's slugs from the version-2 document, so the first apply records them and reports any field the env shell
declares differently; `reset --env` clears that.

### What it covers

The edge states the starter files hold, by surface: the manifest `product:scenario-retirement` is checked against.

| Surface      | Edge states present                                                                                                                                                                                                                                                   |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Chunk status | All nine: `not_ready`, `ready`, `running`, `delivering`, `paused`, `waiting_on_human`, `needs_human`, `done`, `stopped`                                                                                                                                               |
| Chunk shape  | Two work refs on one chunk; one chunk across two repositories; a blocked chunk behind a prerequisite; a hub-authored work item; a 200-character title; a non-ASCII title; three urgencies, one custom with an emoji                                                   |
| Waiting      | An open question with options; three open questions on one chunk; an answered question not yet delivered; a graph-declared human gate; a runner-imposed gate                                                                                                          |
| Needs human  | Escalations for `retries-exhausted`, `spend-cap`, `forge-auth`, `bounce-cap`                                                                                                                                                                                          |
| Delivery     | Open pull requests with checks pending; a merged one; two conflict bounces on one chunk; failed-check bounces; one chunk with one repository landed and the other waiting on checks                                                                                   |
| Cost         | Exact cost; a cost-partial chunk (a usage row with no cost); six hours of generated usage behind a spend cap                                                                                                                                                          |
| Runners      | Online, offline 8 h, never connected, fleet-paused, locally paused with a reason, retired; two runners sharing a name; a host with two runners; a subscription at 96%; a usage sample miss; a declared empty roster; a declining lever; a name longer than any column |
| Runner panel | The env's own runner holds a lease parked on an open ask, an escalated lease under an open takeover, and a finalized and an open transcript                                                                                                                           |
| People       | An admin, a contributor, a guest, an open invitation                                                                                                                                                                                                                  |
| Gardening    | Two routines on a weekly cadence; proposals open, passed, accepted and minted, accepted and declined                                                                                                                                                                  |
| Forge        | Issues never ingested; a closed-as-not-planned issue; a 14-comment thread; labels; a second project's repository with real history                                                                                                                                    |
| Event log    | All three severities, including `worker-lost`, `needs-human`, `forge-rate-limited`, `flow-landed`, and 30 generated rows                                                                                                                                              |
| Overflow     | A runner name, a custom node name, and an artifact name each long enough to overflow any column (the `--stress` extremes)                                                                                                                                             |

### Scale

`fixtures/scale/` holds a 100-chunk world: a shell with one project, a backlog of 100 issues, and an activity of 100
chunks, each tied to one of the issues. Its script builds the largest world of engineering:bulk-apply two ways: as one
apply of a 100,000-chunk world it generates from those files, and as the 100-chunk world applied 1,000 times, each apply
with its own `--prefix` and `--seed`, which spreads the chunks over 1,000 projects (product:fixture-scale). Rerunning
either writes nothing. The times `guide.md` states are its runs on the reference machine; a run anywhere else proves the
counts and the reruns, not the times.

## Workspace and harness changes

Each row lands with the change that builds what it names, and the rows marked so with `scenario`'s removal. The harness
files are in the `blizzard-context` repo, the workspace files in the workspace repo, and the test files in the
`blizzard` repo.

| File                                                                                                                         | Change                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ---------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| workspace `.winter/config/winter-service-process-compose/hub-host.sh`                                                        | As above                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| workspace `.winter/config/winter-service-process-compose/config.toml`                                                        | The hub service's comment says it applies the env shell, not that it seeds forge records; the forge service's says its state is in `$BZ_FORGE_RUNTIME`                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| workspace `.winter/config.toml`                                                                                              | `BZ_FORGE_RUNTIME = "${BZ_WORKSPACE_DIR}/${WINTER_ENV}/.winter/state/forge"` in the feature band, beside `BZ_HUB_RUNTIME`                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| workspace `context/project/hub-data-modes.md`                                                                                | The seeded-mock-stack mode names `fixture apply`, `reset --env`, and `starter` instead of the stubbed `fixture` subgroup                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `blizzard-context` `verification/blizzard/manual.md`                                                                         | `blizzard:manual-hub`'s loop walk keeps working as written on a bare env, since the env shell links `toy-api` and `toy-web` to `default` on every `up`, as `hub-host.sh` does today. On an env holding the starter world it does not: the runner is locally paused, and the hand re-mint leaves the forge's pull requests without their branches. So steps 1 and 2 become `blizzard-mock-data reset --env <env>`, which mints the fixture workspace with the workspace root as its winter source, writes the fence marker, clears the forge, and unpauses the runner; steps 3 and 4 stand |
| `blizzard-context` `tooling/store-seeding.md`                                                                                | With `fixture list`'s removal, its "do not reach for" paragraph names only `fixture apply`; once every kind applies, that paragraph goes and the guide points at `fixture apply` and `starter`. It names `reset --env` beside `reset --store`. Its `scenario` sections go with `scenario`                                                                                                                                                                                                                                                                                                 |
| `blizzard-context` `verification/blizzard/tools.md`                                                                          | `tool:mock-data`'s "`fixture list\|apply` is a stub" line drops `list` with `fixture list`'s removal, then names the fixture verbs, `reset --env`, and `starter`; with `scenario`'s removal, its `scenario` bullet goes                                                                                                                                                                                                                                                                                                                                                                   |
| `blizzard-context` `verification/blizzard/manual-mock.md`, `verification/blizzard.md`, `verification/blizzard/manual-web.md` | With `scenario`'s removal: `blizzard-mock:manual-seeded-board` and `blizzard-mock:manual-seeded-fleet` seed with `starter`, and the setups that cite them follow                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `blizzard-context` `verification/blizzard/commands/mock.md`                                                                  | `blizzard-mock:e2e` covers the env-shaped fixture checks, which mint a scratch winter workspace and need the sibling blizzard                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| `blizzard-context` `scripts/registry-copies.json`                                                                            | With `scenario`'s removal: the `scenario-seed-statuses` entry goes with the `STATUS_ORDER` it probes                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `blizzard` `tests/service/mock_fleet/test_mock_data_seeding_service.py`                                                      | With `scenario`'s removal: its `scenario board` test goes, and its `create` tests stand. An applied world passing `blizzard dev check-invariants` (fixture format, Flows) carries its claim that seeded status agrees with the hub's derivation                                                                                                                                                                                                                                                                                                                                           |
| `blizzard` `tests/rehearsal/journey.py`                                                                                      | Before `scenario`'s removal: its baseline seed, `scenario fleet` run from the baseline's own blizzard-mock, becomes a fixed sequence of that mock's `create` verbs against the same throwaway hub and seed-host runner stores, SQLite and Postgres alike (decision:advanced-mocking/rehearsal-seeding). It seeds a runner, a graph, and chunks with their leases, questions, decisions, escalations, bounces, artifacts, usage, and events in the hub store, and leases, usage, a local pause, and transcript segments in the runner store                                                |
