# Control new work on one runner

## Interfaces

`product:pause-parity`. `--dir DIRECTORY` selects HTTP over `DIRECTORY/host.sock` (default `BZ_RUNNER_DIR`, then cwd).
Where listed, `--runner-url URL` selects TCP (`BZ_RUNNER_URL`). Two explicit transport options conflict. Explicit input
beats environment, then default; an environment tie selects the socket. `--runner RUNNER` matches a name or ID from
`GET /api/host/runners`. Without it, a runner-scoped operation requires exactly one record. Never fall back to a stopped
store.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter runner start --runner "$RUNNER_ID" --by maintenance
```

### `winter runner pause`

Prevent new workers from starting on this runner. Active workers continue. While paused the runner does not kill a
stalled worker or escalate an exhausted retry budget. This works without a Hub connection and does not set a Hub pause.

```text
winter runner pause [--by ACTOR] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--by`: Who is pausing, recorded as the actor. Default: `operator`.

**HTTP:** `PATCH /runners/{runner_id}/api/runner`. Success: 200 · object with `hub_paused`, `local_paused`, `paused`,
`runner_id`, `runner_name`.

**Result:** Send `{"paused":true,"by":"ACTOR"}`. Print the runner name and any separate Hub pause.

### `winter runner start`

Clear only the local pause. This works while the Hub is unreachable. An independent Hub pause continues to block new
claims until `winter hub runner resume RUNNER_ID`. No process is launched.

```text
winter runner start [--by ACTOR] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--by`: Who is starting, recorded as the actor. Default: `operator`.

**HTTP:** `PATCH /runners/{runner_id}/api/runner`. Success: 200 · object with `hub_paused`, `local_paused`, `paused`,
`runner_id`, `runner_name`.

**Result:** Send `{"paused":false,"by":"ACTOR"}`. Print the runner name and whether a Hub pause remains.

### `winter runner clear-floor`

Open a usage-limit floor now, before its reset: a subscription's with `--subscription`, for every runner spending it, or
with `--runner` the floor of a runner spending none. Exactly one of the two. A runner that spends a subscription refuses
`--runner`, naming the subscription to clear instead.

```text
winter runner clear-floor [--subscription SUBSCRIPTION] [--by ACTOR] [--dir DIRECTORY] [--runner-url URL] \
  [--runner RUNNER]
```

- `--subscription`: The declared subscription whose usage-limit floor to open, for every runner spending it.
- `--by`: Who is clearing, recorded as the actor. Default: `operator`.

**HTTP:** `POST /api/host/subscriptions/{slug}/floor/clear` or `POST /runners/{runner_id}/api/runner/floor/clear`.

Both return 200 with `by`, `cleared_at` and `slug`. Text names the supplied selector and says held starts go ahead on
their next ask. On `runner-spends-subscription` read `detail.slug` and point to `--subscription`.

**Result:** With `--subscription` address that host subscription, otherwise the selected runner. Send `by` and report
exactly which floor cleared.

## Flows

Local and Hub pauses are independent. A new worker may start only if both pauses are clear and capacity and usage limits
permit it. A subscription floor affects all its spenders; choose that endpoint before attempting runner selection. Never
clear a different limit after a refusal.

Pause prints `runner NAME is now locally paused — it starts no new workers`; start prints
`runner NAME is no longer locally paused`. Only if `hub_paused` is true, add the resume command with the returned ID, or
point to `winter hub runner list` if the ID is null.
