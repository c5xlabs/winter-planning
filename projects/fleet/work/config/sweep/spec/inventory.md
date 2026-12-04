# Inventory

Every tuning knob still fixed in code: a number an operator would change to make the fleet behave differently. Each is
listed by the level it is proposed to be set at (`decision:config/sweep/constant-owners`). Paths are under
`blizzard/src/blizzard/`. **Lifetime** is filled where `epic:config/runtime` already agreed one
([settings.md](../../../../delivered/config/runtime/spec/settings.md) §Lifetimes for constants the sweep will promote);
a blank one is still to be chosen.

## Hub

| Knob                                | Where                                | Today  | What it governs                                                     | Lifetime |
| ----------------------------------- | ------------------------------------ | ------ | ------------------------------------------------------------------- | -------- |
| `EVENT_DERIVATION_INTERVAL_SECONDS` | `hub/app.py`                         | 60 s   | Time between passes that turn transcripts into events               | `pass`   |
| `CLOSE_DRAIN_INTERVAL_SECONDS`      | `hub/app.py`                         | 60 s   | Time between passes that close finished work items on the forge     | `pass`   |
| `TENANT_TEARDOWN_INTERVAL_SECONDS`  | `hub/app.py`                         | 30 s   | Time between passes that delete a removed tenant's rows             | `pass`   |
| `CADENCE_INTERVAL_SECONDS`          | `hub/app.py`                         | 60 s   | Time between passes that mint scheduled errands                     |          |
| `TICK_SECONDS`                      | `hub/delivery/flow_driver.py`        | 2 s    | How often delivery runs when nothing wakes it                       | `pass`   |
| `STALE_AFTER`                       | `hub/domain/runners/registration.py` | 5 min  | How long a runner or host can go unheard before it shows as offline |          |
| `EXTERNAL_USAGE_STALE_AFTER`        | `hub/domain/runners/registration.py` | 15 min | When a runner's subscription-usage reading counts as stale          |          |
| `IDLE_TTL`                          | `hub/auth/service.py`                | 24 h   | How long a signed-in session survives without use                   | `pass`   |
| `ABSOLUTE_MAX_AGE`                  | `hub/auth/service.py`                | 30 d   | Longest a signed-in session lasts at all                            | `pass`   |

## Graph node

A node already sets `retries.max`, `checks_timeout`, `bounce_cap`, `poll_interval`, and `poll_timeout`; only their
fallback defaults are fixed. The default stays with the daemon that runs the node: the runner for a runner node, the hub
for a hub node.

| Knob                    | Where                                        | Today | What it governs                                                                                 | Default set on | Lifetime  |
| ----------------------- | -------------------------------------------- | ----- | ----------------------------------------------------------------------------------------------- | -------------- | --------- |
| `DEFAULT_RETRIES_MAX`   | `runner/loop/context.py`                     | 2     | Retries for a node that sets none                                                               | runner         | `session` |
| `DEFAULT_CHECK_TIMEOUT` | `runner/lifecycle/judgement/check_runner.py` | 600 s | Time limit on each check for a node that sets none                                              | runner         | `session` |
| `DEFAULT_BOUNCE_CAP`    | `hub/domain/graph/model.py`                  | 5     | Times a change may be kicked back before a hub node escalates                                   | hub            | `session` |
| `DEFAULT_POLL_INTERVAL` | `hub/domain/delivery/flows.py`               | 30 s  | How often a waiting hub node checks again                                                       | hub            | `pass`    |
| `DEFAULT_POLL_TIMEOUT`  | `hub/domain/delivery/flows.py`               | 3 h   | How long a waiting hub node waits before failing                                                | hub            | `pass`    |
| `STUCK_AFTER`           | `hub/domain/delivery/flows.py`               | 3     | Hub turns cut short in a row before the node escalates                                          | hub            | `pass`    |
| `PARK_POLL_FLOOR`       | `hub/domain/delivery/flows.py`               | 2 min | Shortest poll while a change waits to merge, overriding `poll_interval`                         | hub            | `pass`    |
| `action_pass_seconds`   | `hub/config_defaults.py`                     | 300 s | Time limit on one hub action; already a hub-wide setting                                        | hub            | `pass`    |
| produces nudge          | `runner/lifecycle/judgement/judgement.py`    | 1     | Reminders a worker gets when it has not produced its declared output                            | runner         |           |
| inherited CI rerun      | `hub/delivery/actions/landing/checks.py`     | 1     | Times a CI failure inherited from the base branch is rerun                                      | hub            |           |
| worker time limit       | none                                         | none  | Longest a worker may run; today only `HEARTBEAT_STALENESS_THRESHOLD` (1 h of silence) bounds it | runner         |           |

## Repository

| Knob    | Where                                      | Today  | What it governs                                                                   |
| ------- | ------------------------------------------ | ------ | --------------------------------------------------------------------------------- |
| `GRACE` | `hub/domain/actions/check_observations.py` | 10 min | How long a commit with no CI checks waits before escalating, unless `allow_no_ci` |

## Forge

| Knob                      | Where                                  | Today      | What it governs                                                      | Lifetime |
| ------------------------- | -------------------------------------- | ---------- | -------------------------------------------------------------------- | -------- |
| `ATTEMPT_TIMEOUT_SECONDS` | `hub/forge/internal/github_landing.py` | 30 s       | Time limit on one forge call                                         | `pass`   |
| `RETRY_DELAYS_SECONDS`    | `hub/forge/internal/github_landing.py` | 1 s, 3 s   | Waits before the second and third try when the forge is down         | `pass`   |
| rate budget thresholds    | `hub/forge/budget.py`                  | 20 %, 40 % | Share of the rate budget that must remain for lower-priority callers |          |

## Work source

| Knob               | Where                                 | Today | What it governs                        |
| ------------------ | ------------------------------------- | ----- | -------------------------------------- |
| `HELD_FOR`         | `hub/work_sources/held_reads.py`      | 5 min | How long a fetched work item is reused |
| `_TIMEOUT_SECONDS` | `hub/work_sources/internal/client.py` | 30 s  | Time limit on one work-source call     |

## Host

Shared by every runner on one machine.

| Knob                      | Where                                | Today            | What it governs                                                                                          | Lifetime |
| ------------------------- | ------------------------------------ | ---------------- | -------------------------------------------------------------------------------------------------------- | -------- |
| `_HTTP_TIMEOUT`           | `runner/loop_wiring.py`              | 30 s             | Time limit on the runner loop's calls to the hub                                                         | `pass`   |
| `SHUTDOWN_DRAIN_DEADLINE` | `runner/lifecycle/shutdown_drain.py` | 60 s             | How long shutdown waits for workers before killing them                                                  | `pass`   |
| store retention windows   | `runner/store/internal/`             | 7 d, 1 d ×4, 8 d | How long sent results, heartbeats, observations, usage samples, renewals, and usage-limit marks are kept | `pass`   |
| `SESSION_TTL`             | `runner/auth/session.py`             | 8 h              | How long a sign-in to the runner's page lasts                                                            |          |

## Workspace

Set on the host's workspace record.

| Knob                   | Where                                                     | Today | What it governs                                    | Lifetime  |
| ---------------------- | --------------------------------------------------------- | ----- | -------------------------------------------------- | --------- |
| `CLONE_TIMEOUT`        | `runner/environments/internal/basic_provider.py`          | 300 s | Time limit on every git call of the basic provider | `session` |
| `ENV_GIT_TIMEOUT`      | `runner/environments/internal/git.py`                     | 60 s  | Time limit on git calls of the winter provider     | `session` |
| `WORKTREE_GIT_TIMEOUT` | `runner/environments/internal/subprocess_worktree_git.py` | 60 s  | Time limit on checking a declared commit exists    | `session` |
| `WINTER_CLI_TIMEOUT`   | `runner/environments/internal/winter_cli.py`              | 120 s | Time limit on every `winter` call                  | `session` |

## Runner

| Knob                              | Where                                                            | Today           | What it governs                                                              | Lifetime |
| --------------------------------- | ---------------------------------------------------------------- | --------------- | ---------------------------------------------------------------------------- | -------- |
| `HEARTBEAT_STALENESS_THRESHOLD`   | `runner/leases/activity.py`                                      | 1 h             | Silence after which a worker counts as hung                                  | `pass`   |
| `NO_PROGRESS_THRESHOLD`           | `runner/leases/activity.py`                                      | 15 min          | Time without progress before a live worker is flagged                        |          |
| `ELICITATION_STALENESS_THRESHOLD` | `runner/leases/elicitation.py`                                   | 15 min          | How long a lost verdict request may go before it is relaunched or given up   | `pass`   |
| overload backoff                  | `runner/leases/overload.py`                                      | 60 s, 15 min, 5 | First wait, longest wait, and tries after the provider reports overload      | `pass`   |
| `FLOOR_UNCONFIRMED_GRACE`         | `runner/throttle/floor.py`                                       | 1 h             | How long a usage-limit hold waits past its reset for a reading to confirm it | `pass`   |
| `FLOOR_NO_RESET_FALLBACK`         | `runner/throttle/floor.py`                                       | 30 min          | Reset assumed for a usage limit that names none                              | `pass`   |
| `_TAIL_MAX_CHARS`                 | `runner/lifecycle/judgement/internal/subprocess_check_runner.py` | 4000            | Characters of check output shown to the judge                                |          |

## Harness

Set on the runner's section for that harness (`decision:config/sweep/adapter-reach`). Paths are under `runner/harness/`.

| Knob                                     | Where                       | Today                | What it governs                                                        |
| ---------------------------------------- | --------------------------- | -------------------- | ---------------------------------------------------------------------- |
| `DEFAULT_IDENTITY_AWAIT_TIMEOUT_SECONDS` | `adapter.py`                | 60 s                 | Wait for a new session to report its id; the runner loop waits with it |
| `DEFAULT_WORKER_MODEL`                   | `claude_code/adapter.py`    | `claude-opus-5`      | Claude Code model used when nothing else names one                     |
| transcript read limits                   | `claude_code/transcript.py` | 64 MiB, 8 MiB, 1 MiB | Largest transcript file read, batch sent, and tail read for context    |

## Hub and runner values that depend on each other

Each pair works only while the rule between them holds, and today nothing checks it. Each side gets its own setting
whose account states the rule; a hub setting that runners follow is `epic:config/shared-settings`
(`decision:config/sweep/hub-settings-runners-follow`).

| Hub                                                | Runner                                                      | Rule                                                          |
| -------------------------------------------------- | ----------------------------------------------------------- | ------------------------------------------------------------- |
| `STALE_AFTER` (5 min)                              | `tick_seconds` (30 s, a setting)                            | The runner checks in more often than the hub calls it offline |
| `EXTERNAL_USAGE_STALE_AFTER` (15 min)              | `subscription[].sample_interval_seconds` (5 min, a setting) | The runner reads usage more often than the hub calls it stale |
| `transcripts.record_max_bytes` (10 MiB, a setting) | `[transcripts] record_max_bytes` (8 MiB, a setting)         | The hub accepts any record the runner sends                   |

## Values inside one daemon that must move together

Checked when either side is changed (`engineering:config/runtime/paired-settings-checked`), or replaced by one value.

| One side                           | Other side                                               | Rule                                                                   |
| ---------------------------------- | -------------------------------------------------------- | ---------------------------------------------------------------------- |
| `CLOSE_DRAIN_BACKOFF_BASE_SECONDS` | `CLOSE_DRAIN_INTERVAL_SECONDS`                           | Equal; the backoff reads the interval instead of keeping its own value |
| heartbeat retention (1 d)          | `HEARTBEAT_STALENESS_THRESHOLD`                          | Rows are kept longer than staleness looks back                         |
| `SHUTDOWN_DRAIN_DEADLINE`          | parked-survivor threshold in `runner/lifecycle/model.py` | Move together                                                          |

## Already settable in code, never set

These take a value as an argument, but production always passes the default, so they read as configurable and are not:
the session lifetimes (`AuthService`), `stale_after` (`LocalLeaseService`), `deadline_seconds` (shutdown drain),
`timeout` (`RunnerStepper`), and `default_retries_max` (`LoopConfig`). The hub's transcript caps take
`override or default`, so an override of `0` silently becomes the default.

## Left in code

Everything else stays in code. Promoting one later is a small change when someone has a reason to move it.

- **Load-bearing:** the numbers correctness depends on, as listed in
  [settings.md](../../../../delivered/config/runtime/spec/settings.md) §Pinned, and the numbers that must match a
  harness's own behaviour, such as Claude Code's heartbeat period, the admitted versions, and the OpenCode compaction
  reserve.
- **Shutdown waits:** how long the web server, the action loop, and trace sending wait while a daemon stops.
- **Short internal polls and waits:** the sub-second and few-second polls and settle times throughout, including the
  OpenCode v1 identity poll and almost all of the OpenCode v2 driver, service, and attend waits.
- **Database and server tuning:** SQLite lock wait and memory sizes, HTTP keep-alive, live-update keepalive.
- **Housekeeping sizes and floors:** batch and pass limits for drains, teardown, cadence, and transcript sending; how
  often a full pass is forced; how often old rows are pruned; buffered transcript bytes; the trace rate limit.
- **Retry details:** close-drain backoff cap and pass limit, outage backoff cap, forge rate-limit fallback wait, retry
  counts on optimistic writes.
- **Sign-in flow timings:** how long a browser sign-in or CLI code stays valid, how often session expiry is extended,
  the token the hub hands a runner and the clock difference the runner allows on it.
- **Other calls' timeouts:** the runner's other calls to the hub (dashboard, analytics, gate decisions, transcript push,
  forwarded worker calls and their retries), the host's own hub calls, sign-in provider calls, forge app-token,
  credential-check, and commit-lookup calls, subscription renewal and usage calls, and the harnesses' version, export,
  and permission calls.
- **Caches and memo windows:** the forge repository check, app-token renewal lead, harness health refresh.
- **Everything else small:** page sizes, cache sizes, display limits, the transcript shrink algorithm, how often a live
  worker is checked on, how long a failed loop pass waits to retry, the CLI's own timeouts, and selftest and
  compatibility-proof tooling.
