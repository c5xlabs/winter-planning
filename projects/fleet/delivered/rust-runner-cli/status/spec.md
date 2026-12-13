# Inspect and exercise a running host

## Interfaces

`product:status-parity`. `--dir DIRECTORY` selects HTTP over `DIRECTORY/host.sock` (default `BZ_RUNNER_DIR`, then cwd).
Where listed, `--runner-url URL` selects TCP (`BZ_RUNNER_URL`). Two explicit transport options conflict. Explicit input
beats environment, then default; an environment tie selects the socket. `--runner RUNNER` matches a name or ID from
`GET /api/host/runners`. Without it, a runner-scoped operation requires exactly one record. Never fall back to a stopped
store.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter runner status --dir "$HOST_DIR" --runner "$RUNNER_ID" --json
```

### `winter runner status`

Show the selected runner’s identity, pauses, capacity, last tick, Hub connectivity, leases, held environments,
questions, escalations, takeovers, subscriptions and diagnostics. Hub unavailability is reported as data rather than a
failure of the local status command.

```text
winter runner status [--json] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--json`: Print the view as one JSON object, or on failure one error object, instead of text; the exit code is the
  same.

**HTTP:** `GET /runners/{runner_id}/api/runner` → `GET /runners/{runner_id}/api/leases` → `GET /api/host/environments` →
`GET /runners/{runner_id}/api/asks` → `GET /runners/{runner_id}/api/escalations` →
`GET /runners/{runner_id}/api/takeovers` → `GET /api/host/subscriptions` → `GET /runners/{runner_id}/api/harness-health`
→ `GET /runners/{runner_id}/api/traces/status` → `GET /runners/{runner_id}/api/gate-decisions`.

**Result:** `--json` emits the aggregate described below. On an operational error it emits `{"error":{"message":"…"}}`
on stdout and exits 1. A usage failure during the read keeps exit 2 with the same envelope; argument parsing errors use
ordinary usage output. Never print a partial required view.

### `winter runner selftest`

Check CODING_HARNESS still works before an unattended period: runs it against a throwaway scratch repo — a spawn, a
trivial edit and commit, a verdict, an automated resume, and the resume command — touching no chunk, environment, or
hub. Prints each check and exits non-zero when any fails; refused for an unknown coding harness.

```text
winter runner selftest CODING_HARNESS [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

**HTTP:** `POST /runners/{runner_id}/api/selftests` → `GET /runners/{runner_id}/api/selftests/{selftest_id}`.

POST returns 201 and GET returns 200 with `id`, `harness`, `status`, `settled`, `checks` and `error`.

**Result:** POST `{"harness":"CODING_HARNESS"}`. While `status` is `running`, poll the returned `id` every 200 ms for up
to 600 s. Print `[PASS] NAME: DETAIL` or `[FAIL] NAME: DETAIL` for each check. Only `passed` succeeds; print the ID and
harness. Report timeout or failure, including any `error`, on stderr and exit 1.

### `winter runner tick`

Ask the running host for one pass. Target a single runner or use `--host` for the host-wide pass. Do not execute a local
pass when the socket is absent.

```text
winter runner tick [--dir DIRECTORY] [--runner RUNNER] [--host]
```

- `--host`: Run the host-wide pass of a running host instead of a runner's; refused when no host is running.

**HTTP:** `POST /api/host/ticks` or `POST /runners/{runner_id}/api/ticks`.

Both return 200 with `outcome`, `started_at`, `finished_at` and `error`.

**Result:** Reject `--host` with `--runner`. Use the host route only for `--host`. Print `tick complete` and exit 0 only
for `outcome: "completed"`. Both POSTs are bodyless. An in-progress refusal or any other outcome exits 1; include the
returned error or `no reason reported`.

## Flows

Collect required sections before printing. `runner` is the runner view. Keep only non-ended `leases`,
`held_environments` held by this runner, its `unmatched_bindings`, `open_asks` from `open=true`, `escalations`,
`open_takeovers` and `subscriptions` naming this runner as a spender. Fetch `harness_health` only when an escalation
reports no acceptable harness; otherwise return `{"state":"not-requested"}`. Successful optional sections use
`{"state":"ok","answer":…}`. A non-2xx trace or gate read produces `{"state":"unavailable","status":N}` for `traces` or
`gate_decisions` without suppressing the rest.

Take list rows from `items`, except environments from `workspaces[].items` (require `held` and matching `runner_id`),
unmatched bindings from `runner.unmatched_bindings` and gates from `decisions`. Filter leases by `liveness` and
subscriptions by `spenders`. Keep the entire trace status as `answer`. Transport errors and unreadable successes fail
even an optional read.

Serialize the assembled view on one line, omitting fields absent from decoded records rather than filling in defaults.
In text start with name, ID (`not registered` if missing), tenant and workspace. Show identity when present, effective
pause with local and Hub brakes, throttle, capacity by binding, routing conflicts, Hub reachability and buffer depth,
last tick, gates and served projects. Use `never` for absent contact and tick times.

Then show leases, held environments, any unmatched bindings, open asks, gate decisions, escalations, open takeovers,
subscriptions and any harness telemetry. Include counts even for empty lease, environment, ask, escalation, takeover and
subscription lists. Show takeover and resume commands on escalations when supplied. For `no-acceptable-harness` list
each harness's availability and cause. Distinguish never sampled, successful samples and misses; prefer `miss_reason`
over `condition` and include renewal details when available.
