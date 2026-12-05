# Inventory

Every tuning knob the epic promotes, by the level it is set at (`decision:config/sweep/constant-owners`), with the key
or field that replaces it. Code paths are under `blizzard/src/blizzard/`. A key's path is as its daemon's contract
document spells it (`contracts/config/hub.json`, `contracts/config/host.json`). Every default is today's value
(`engineering:today-defaults`); every lifetime follows `engineering:config/promoted-constant-lifetime`.

The runner offline cutoff (`STALE_AFTER`) is promoted to `runner_offline_after_seconds` by `epic:advanced-mocking`
(`decision:advanced-mocking/offline-cutoff-setting`), not here; this epic's account for its pair depends on that epic.

## Hub

Hub-wide keys in `hub/config_keys.py::HUB_REGISTRY`. The hub holds only `pass` entries.

| Key                                        | Type      | Default   | Replaces                                                                    | `lifetime` | Range               |
| ------------------------------------------ | --------- | --------- | --------------------------------------------------------------------------- | ---------- | ------------------- |
| `sweeps.event_derivation.interval_seconds` | `INTEGER` | `60`      | `hub/app.py::EVENT_DERIVATION_INTERVAL_SECONDS`                             | `pass`     | > 0                 |
| `sweeps.close_drain.interval_seconds`      | `INTEGER` | `60`      | `hub/app.py::CLOSE_DRAIN_INTERVAL_SECONDS`; also the close-drain retry base | `pass`     | > 0                 |
| `sweeps.tenant_teardown.interval_seconds`  | `INTEGER` | `30`      | `hub/app.py::TENANT_TEARDOWN_INTERVAL_SECONDS`                              | `pass`     | > 0                 |
| `sweeps.cadence.interval_seconds`          | `INTEGER` | `60`      | `hub/app.py::CADENCE_INTERVAL_SECONDS`                                      | `pass`     | > 0                 |
| `delivery_tick_seconds`                    | `NUMBER`  | `2.0`     | `hub/delivery/flow_driver.py::TICK_SECONDS`                                 | `pass`     | > 0                 |
| `runner_usage_stale_after_seconds`         | `INTEGER` | `900`     | `hub/domain/runners/registration.py::EXTERNAL_USAGE_STALE_AFTER`            | `pass`     | > 0                 |
| `auth.session_idle_seconds`                | `INTEGER` | `86400`   | `hub/auth/service.py::IDLE_TTL`                                             | `pass`     | > 0                 |
| `auth.session_max_age_seconds`             | `INTEGER` | `2592000` | `hub/auth/service.py::ABSOLUTE_MAX_AGE`                                     | `pass`     | > 0                 |
| `node_defaults.bounce_cap`                 | `INTEGER` | `5`       | `hub/domain/graph/model.py::DEFAULT_BOUNCE_CAP`                             | `pass`     | > 0                 |
| `node_defaults.poll_interval_seconds`      | `INTEGER` | `30`      | `hub/domain/delivery/flows.py::DEFAULT_POLL_INTERVAL`                       | `pass`     | > 0                 |
| `node_defaults.poll_timeout_seconds`       | `INTEGER` | `10800`   | `hub/domain/delivery/flows.py::DEFAULT_POLL_TIMEOUT`                        | `pass`     | > 0                 |
| `node_defaults.stuck_after`                | `INTEGER` | `3`       | `hub/domain/delivery/flows.py::STUCK_AFTER`                                 | `pass`     | > 0                 |
| `node_defaults.park_poll_floor_seconds`    | `INTEGER` | `120`     | `hub/domain/delivery/flows.py::PARK_POLL_FLOOR`                             | `pass`     | > 0                 |
| `node_defaults.ci_reruns`                  | `INTEGER` | `1`       | the single rerun in `hub/delivery/actions/landing/checks.py::failed_checks` | `pass`     | >= 0; 0 is no rerun |

`node_defaults.bounce_cap` is `pass` by `decision:config/sweep/hub-defaults-pass`.

`action_pass_seconds` stays the hub-wide default for a node's `action_timeout_seconds`
([graph-nodes.md](./graph-nodes.md)).

## Graph node

New keys a graph author writes on a node. Each falls back to its daemon's `node_defaults` key, then to the code default
(`engineering:node-default-chain`).

| Node key                  | Node kind | Falls back to                               | Replaces                                                       |
| ------------------------- | --------- | ------------------------------------------- | -------------------------------------------------------------- |
| `stuck_after`             | hub       | `node_defaults.stuck_after`                 | `STUCK_AFTER`                                                  |
| `park_poll_floor_seconds` | hub       | `node_defaults.park_poll_floor_seconds`     | `PARK_POLL_FLOOR`                                              |
| `action_timeout_seconds`  | hub       | `action_pass_seconds`                       | the hub-wide action bound                                      |
| `ci_reruns`               | hub       | `node_defaults.ci_reruns`                   | the single inherited-CI rerun                                  |
| `nudges`                  | runner    | `runner[].node_defaults.nudges`             | the single produces nudge (`runner/lifecycle/judgement/`)      |
| `time_limit_seconds`      | runner    | `runner[].node_defaults.time_limit_seconds` | nothing: today only `HEARTBEAT_STALENESS_THRESHOLD` bounds one |

## Repository, forge, and work source

Fields on the hub's tenant records ([records.md](./records.md)). Each is nullable; null is the code default.

| Record      | Field                       | Type           | Default      | Replaces                                                        |
| ----------- | --------------------------- | -------------- | ------------ | --------------------------------------------------------------- |
| repository  | `no_ci_grace_seconds`       | integer        | `600`        | `hub/domain/actions/check_observations.py::GRACE`               |
| forge       | `attempt_timeout_seconds`   | number         | `30.0`       | `hub/forge/internal/github_landing.py::ATTEMPT_TIMEOUT_SECONDS` |
| forge       | `retry_delays_seconds`      | list of number | `[1.0, 3.0]` | `hub/forge/internal/github_landing.py::RETRY_DELAYS_SECONDS`    |
| forge       | `rate_reserve_watching_pct` | integer        | `20`         | the `WATCHING` threshold in `hub/forge/budget.py::_admits`      |
| forge       | `rate_reserve_sweeping_pct` | integer        | `40`         | the `SWEEPING` threshold in `hub/forge/budget.py::_admits`      |
| work source | `held_for_seconds`          | integer        | `300`        | `hub/work_sources/held_reads.py::HELD_FOR`                      |
| work source | `timeout_seconds`           | number         | `30.0`       | `hub/work_sources/internal/client.py::_TIMEOUT_SECONDS`         |

## Host

Top-level and table keys in `runner/config_keys.py::_HOST_KEYS`, held in the host record.

| Key                                    | Type      | Default | Replaces                                                                                        | `lifetime` | Range                  |
| -------------------------------------- | --------- | ------- | ----------------------------------------------------------------------------------------------- | ---------- | ---------------------- |
| `hub_timeout_seconds`                  | `NUMBER`  | `30.0`  | `runner/loop_wiring.py::_HTTP_TIMEOUT`                                                          | `pass`     | > 0                    |
| `shutdown_drain_seconds`               | `NUMBER`  | `60.0`  | `runner/lifecycle/shutdown_drain.py::SHUTDOWN_DRAIN_DEADLINE`                                   | `pass`     | > 0                    |
| `auth.session_seconds`                 | `INTEGER` | `28800` | `runner/auth/session.py::SESSION_TTL`                                                           | `pass`     | > 0                    |
| `workers.hung_after_seconds`           | `INTEGER` | `3600`  | `runner/leases/activity.py::HEARTBEAT_STALENESS_THRESHOLD`                                      | `pass`     | > 0                    |
| `workers.no_progress_after_seconds`    | `INTEGER` | `900`   | `runner/leases/activity.py::NO_PROGRESS_THRESHOLD`                                              | `pass`     | > 0                    |
| `retention.outbound_days`              | `INTEGER` | `7`     | `runner/store/internal/outbound_store.py::_OUTBOUND_RETENTION_WINDOW`                           | `pass`     | >= 1                   |
| `retention.heartbeat_days`             | `INTEGER` | `1`     | `runner/store/internal/lease_liveness_store.py::_HEARTBEAT_RETENTION_WINDOW`                    | `pass`     | >= 1, and see the pair |
| `retention.execution_observation_days` | `INTEGER` | `1`     | `runner/store/internal/execution_observation_store.py::_EXECUTION_OBSERVATION_RETENTION_WINDOW` | `pass`     | >= 1                   |
| `retention.usage_sample_days`          | `INTEGER` | `1`     | `runner/store/internal/host_external_usage_store.py::_EXTERNAL_USAGE_SAMPLE_RETENTION_WINDOW`   | `pass`     | >= 1                   |
| `retention.credential_renewal_days`    | `INTEGER` | `1`     | `runner/store/internal/host_external_usage_store.py::_CREDENTIAL_RENEWAL_RETENTION_WINDOW`      | `pass`     | >= 1                   |

## Workspace

Keys on the host's workspace record.

| Key                                  | Type     | Default                         | Replaces                                                                                                                | `lifetime` | Range |
| ------------------------------------ | -------- | ------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | ---------- | ----- |
| `workspace[].git_timeout_seconds`    | `NUMBER` | unset: `300` basic, `60` winter | `runner/environments/internal/basic_provider.py::CLONE_TIMEOUT`, `runner/environments/internal/git.py::ENV_GIT_TIMEOUT` | `session`  | > 0   |
| `workspace[].winter_timeout_seconds` | `NUMBER` | `120`                           | `runner/environments/internal/winter_cli.py::WINTER_CLI_TIMEOUT`                                                        | `session`  | > 0   |

## Subscription

Keys on the host's subscription record. A usage-limit hold belongs to the subscription it limits.

| Key                                        | Type      | Default | Replaces                                            | `lifetime` | Range |
| ------------------------------------------ | --------- | ------- | --------------------------------------------------- | ---------- | ----- |
| `subscription[].unconfirmed_grace_seconds` | `INTEGER` | `3600`  | `runner/throttle/floor.py::FLOOR_UNCONFIRMED_GRACE` | `pass`     | > 0   |
| `subscription[].assumed_reset_seconds`     | `INTEGER` | `1800`  | `runner/throttle/floor.py::FLOOR_NO_RESET_FALLBACK` | `pass`     | > 0   |

## Runner

Keys in each `[[runner]]` section, held in the runner record.

| Key                                              | Type         | Default | Replaces                                                                          | `lifetime` | Range                                      |
| ------------------------------------------------ | ------------ | ------- | --------------------------------------------------------------------------------- | ---------- | ------------------------------------------ |
| `runner[].node_defaults.retries_max`             | `INTEGER`    | `2`     | `runner/loop/context.py::DEFAULT_RETRIES_MAX`                                     | `session`  | >= 0; 0 is no retry                        |
| `runner[].node_defaults.checks_timeout_seconds`  | `INTEGER`    | `600`   | `runner/lifecycle/judgement/check_runner.py::DEFAULT_CHECK_TIMEOUT`               | `session`  | > 0                                        |
| `runner[].node_defaults.nudges`                  | `INTEGER`    | `1`     | the single nudge in `runner/lifecycle/judgement/exit_route.py::route_exit`        | `session`  | >= 0; 0 is no nudge                        |
| `runner[].node_defaults.time_limit_seconds`      | `INTEGER`    | unset   | nothing: unset is no limit                                                        | `session`  | > 0                                        |
| `runner[].judgement.verdict_stale_after_seconds` | `INTEGER`    | `900`   | `runner/leases/elicitation.py::ELICITATION_STALENESS_THRESHOLD`                   | `pass`     | > 0                                        |
| `runner[].judgement.check_output_chars`          | `INTEGER`    | `4000`  | `runner/lifecycle/judgement/internal/subprocess_check_runner.py::_TAIL_MAX_CHARS` | `pass`     | > 0                                        |
| `runner[].overload.backoff_base_seconds`         | `INTEGER`    | `60`    | `runner/leases/overload.py::BACKOFF_BASE_SECONDS`                                 | `pass`     | > 0                                        |
| `runner[].overload.backoff_cap_seconds`          | `INTEGER`    | `900`   | `runner/leases/overload.py::BACKOFF_CAP_SECONDS`                                  | `pass`     | >= base                                    |
| `runner[].overload.attempts`                     | `INTEGER`    | `5`     | `runner/leases/overload.py::BACKOFF_LIMIT`                                        | `pass`     | > 0                                        |
| `runner[].worker.env`                            | `OPEN_TABLE` | empty   | new ([worker-env.md](./worker-env.md))                                            | `session`  | names per [worker-env.md](./worker-env.md) |
| `runner[].worker.env_file`                       | `STRING`     | unset   | new ([worker-env.md](./worker-env.md))                                            | `session`  | absolute path                              |

## Harness

Keys in a runner's harness tables (`decision:config/sweep/adapter-reach`).

| Key                                                  | Type      | Default         | Replaces                                                            | `lifetime` | Range     |
| ---------------------------------------------------- | --------- | --------------- | ------------------------------------------------------------------- | ---------- | --------- |
| `runner[].harness.identity_timeout_seconds`          | `NUMBER`  | `60.0`          | `runner/harness/adapter.py::DEFAULT_IDENTITY_AWAIT_TIMEOUT_SECONDS` | `pass`     | > 0       |
| `runner[].claude_code.default_model`                 | `STRING`  | `claude-opus-5` | `runner/harness/claude_code/adapter.py::DEFAULT_WORKER_MODEL`       | `session`  | non-empty |
| `runner[].claude_code.transcript.max_file_bytes`     | `INTEGER` | `67108864`      | `runner/harness/claude_code/transcript.py::MAX_FILE_BYTES`          | `session`  | > 0       |
| `runner[].claude_code.transcript.max_batch_bytes`    | `INTEGER` | `8388608`       | `runner/harness/claude_code/transcript.py::MAX_BATCH_BYTES`         | `session`  | > 0       |
| `runner[].claude_code.transcript.context_tail_bytes` | `INTEGER` | `1048576`       | `runner/harness/claude_code/transcript.py::CONTEXT_TAIL_BYTES`      | `session`  | > 0       |

`runner[].claude_code.default_model` is the binding's own default that `epic:config/model-resolution` reports as
`adapter-fallback`: that source keeps its meaning, and its default is this key's value.
`runner[].harness.identity_timeout_seconds` is also read by the selftest, which has no runner settings and reads the
key's declared default.

## Hub and runner values that depend on each other

Each side is its own setting, and each side's account states the rule (`engineering:cross-daemon-accounts`). A hub
setting that runners follow is `epic:config/shared-settings` (`decision:config/sweep/hub-settings-runners-follow`).

| Hub                                                                      | Runner                                         | Rule                                                          |
| ------------------------------------------------------------------------ | ---------------------------------------------- | ------------------------------------------------------------- |
| `runner_offline_after_seconds` (300), once `epic:advanced-mocking` lands | `tick_seconds` (30)                            | The runner checks in more often than the hub calls it offline |
| `runner_usage_stale_after_seconds` (900)                                 | `subscription[].sample_interval_seconds` (300) | The runner reads usage more often than the hub calls it stale |
| `transcripts.record_max_bytes` (10 MiB)                                  | `transcripts.record_max_bytes` (8 MiB)         | The hub accepts any record the runner sends                   |

## Left in code

Everything else stays in code; promoting one later is a small change when someone has a reason to move it.

- **Load-bearing:** the numbers correctness depends on, as listed in
  [settings.md](../../../../delivered/config/runtime/spec/settings.md) §Pinned (the usage-limit retention window among
  them), and the numbers that must match a harness's own behaviour, such as Claude Code's heartbeat period, the admitted
  versions, and the OpenCode compaction reserve.
- **Shutdown waits:** how long the web server, the action loop, and trace sending wait while a daemon stops.
- **Short internal polls and waits:** the sub-second and few-second polls and settle times throughout, including the
  OpenCode v1 identity poll and almost all of the OpenCode v2 driver, service, and attend waits.
- **Database and server tuning:** SQLite lock wait and memory sizes, HTTP keep-alive, live-update keepalive.
- **Housekeeping sizes and floors:** batch and pass limits for drains, teardown, cadence, and transcript sending; how
  often a full pass is forced; how often old rows are pruned; buffered transcript bytes; the trace rate limit.
- **Ratios to a setting:** how many sample intervals a usage reading stays fresh for (`FRESH_SAMPLE_INTERVALS`), which
  scales with `subscription[].sample_interval_seconds`.
- **Display and judgment margins:** how long the runner's status page treats the hub as recently heard
  (`HUB_CONTACT_STALENESS_THRESHOLD`), the shortest wait before a flow is reconciled (`RECONCILE_FLOOR`), and the grace
  added to an action pass's bound (`ACTION_PASS_GRACE`).
- **Retry details:** close-drain retry cap and pass limit, outage backoff cap, forge rate-limit fallback wait, retry
  counts on optimistic writes.
- **Sign-in flow timings:** how long a browser sign-in or CLI code stays valid, how often session expiry is extended,
  the token the hub hands a runner and the clock difference the runner allows on it.
- **Other calls' timeouts:** the runner's other calls to the hub, the host's own hub calls, the commit check before a
  claim (`WORKTREE_GIT_TIMEOUT`, one `ls-remote` confirming a declared commit, which `workspace[].git_timeout_seconds`
  does not cover), sign-in provider calls, forge app-token, credential-check, and commit-lookup calls, subscription
  renewal and usage calls, and the harnesses' version, export, and permission calls.
- **Caches and memo windows:** the forge repository check, app-token renewal lead, the OpenAI credential renewal lead
  (`_RENEWAL_LEAD_WINDOW`), harness health refresh.
- **Everything else small:** page sizes, cache sizes, display limits, the transcript shrink algorithm, how often a live
  worker is checked on, how long a failed loop pass waits to retry, the CLI's own timeouts, and selftest and
  compatibility-proof tooling.
