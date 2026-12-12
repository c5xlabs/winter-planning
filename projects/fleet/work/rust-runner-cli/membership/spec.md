# Maintain runners on a registered host

## Interfaces

`product:membership-parity`. `--dir DIRECTORY` selects HTTP over `DIRECTORY/host.sock` (default `BZ_RUNNER_DIR`, then
cwd). `--runner RUNNER` matches a name or ID from `GET /api/host/runners`. Without it, a runner-scoped operation
requires exactly one record. Never fall back to a stopped store.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter runner add build --project "$PROJECT" --workspace dev --agents 2 --dir "$HOST_DIR"
```

### `winter runner add`

Register NAME on this live host. The host needs its enrollment token, a key capable of sealing credentials and active
workspace bindings. Refuse duplicate names or missing bindings before adding the runner. Leave `.env` and the host file
untouched.

```text
winter runner add NAME [--dir DIRECTORY] --project PROJECT [--project PROJECT]... [--workspace WORKSPACE]... \
  [--agents N]...
```

- `--project`: A project the runner serves, by id or slug; repeat for several.
- `--workspace`: The host's workspace each --project runs in: once for all of them, or once per --project in order.
  Default: the host's only workspace. Repeatable.
- `--agents`: How many agents the runner runs at once, shared by every --project: once for the count, or once per
  --project to sum them into it. Default: 1. Integer, `N>=1`. Repeatable.

**HTTP:** `POST /api/host/runners`. Success: 200 · object with `agents_in_use`, `bindings`, `halted_reasons`,
`max_agents`, `name`, `pause`, `runner_id`, `served`, `start_failure`, `state`, `throttle`.

**Result:** GET `/api/host/workspaces` then `/api/host/subscriptions`. Use `items[].workspace_id` for bindings and
`items[].slug` for subscriptions. Send `name`, an ordered `projects` array of `{project, workspace}` pairs and
`settings` containing `agents` and, only if declared, `subscription: "anthropic"`. Invalid binding or agent counts exit
1 before POST. Print name, returned runner ID, Hub and host addresses and the next-tick start timing.

### `winter runner retire`

Retire one runner at the Hub through the live host. The host drains it on its next tick and retains its identity,
history and settings. A missing host token or held chunks prevent retirement unless the held chunks are explicitly
released with `--force`. Force cannot replace a missing token.

```text
winter runner retire [--dir DIRECTORY] --runner RUNNER [--force]
```

- `--force`: Retire it even while it holds chunks, releasing them.

**HTTP:** `POST /api/host/runners/{runner_id}/retire`. Success: 200 · object with `agents_in_use`, `already`,
`bindings`, `halted_reasons`, `max_agents`, `name`, `pause`, `released_chunk_ids`, `runner_id`, `served`,
`start_failure`, `state`, `throttle`.

**Result:** Match records with an ID. Send `{"force":false}` by default, true for `--force`. When `already` is true
report the existing retirement and succeed. Otherwise list any `released_chunk_ids` and the next-tick drain timing.

### `winter runner token set`

Replace the selected runner’s Hub bearer from stdin. Strip trailing CR/LF, reject an empty token and never echo it.
DIRECTORY and `--dir` select the same host. The running runner takes up the new token on its next check. A retired
identity is refused.

```text
winter runner token set [DIRECTORY] [--dir DIRECTORY] [--runner RUNNER]
```

**HTTP:** `PUT /api/host/runners/{runner_id}/token`. Success: 204.

**Result:** Different explicit directory values exit 2; the positional value outranks the environment. Read stdin before
probing. Resolve the target from host records, reject a missing ID, then PUT `{"token":"…"}` once. Report activation at
next start for `halted`, next check cycle otherwise.

## Flows

Load host configuration from the selected `blizzard-host.toml` for add and retire. Add requires a nonempty host token
before probing: `BZ_HOST_TOKEN` from the process, then top-level `host_token`, then `BZ_HOST_TOKEN` from the directory's
`.env`. Do not forward this credential in the HTTP request. Live retirement leaves the host-token check to the service.

Read `GET /api/host/runners` for retirement and token replacement. Resolve the record by name or ID, including records
that are not currently serving. A failed host request never writes a local store or makes a second registration call
directly to the Hub.
