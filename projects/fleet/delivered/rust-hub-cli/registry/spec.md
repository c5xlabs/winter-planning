# Manage the Hub registry of hosts and runners

## Interfaces

`product:registry-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved bearer
for that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`. With no
selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body unless a
command specifies a projection or document format. Warnings go to stderr.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub runner next "$RUNNER_ID" --tenant "$TENANT" --json
```

### `winter hub runner add`

Add a runner under NAME; prints its hub-minted id and bearer token exactly once. The runner stays never connected until
it first registers with that token; from then on its own configured name replaces NAME. Names need not be unique.

```text
winter hub runner add NAME [--project PROJECT]... [--host HOST_ID] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--project`: A project the runner serves, by id or slug (repeatable). Without it, the runner serves the tenant's
  project when the tenant holds one, and none when it holds several.
- `--host`: Add the runner under this host (an `hs_` id from `winter hub runner-host list`); refused when it is unknown
  or retired.

**HTTP:** `POST /api/runners`. Success: 201 · object with `runner_id`, `runner_name`, `token`.

**Result:** Only the issuance response contains the bearer. Do not replay after a lost response; a new enrollment would
rotate the credential.

### `winter hub runner enroll`

Rotate RUNNER_ID's bearer token; prints the new plaintext exactly once. The previous token, the one `add` issued
included, stops working immediately. Refused when RUNNER_ID is unknown or retired — `reinstate` it first.

```text
winter hub runner enroll RUNNER_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/runners/{runner_id}` → `POST /api/runners/{runner_id}/enrollments`. Success: 201 · object with
`runner_id`, `token`.

**Result:** Read the registration before rotating the bearer. A failed read leaves the old token valid. Print the new
token only in the issuance response.

### `winter hub runner get`

One runner's connection and paused state, by RUNNER_ID — symmetric with `runner list`.

```text
winter hub runner get RUNNER_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/runners/{runner_id}`. Success: 200 · object including `host_id`, `runner_id`, `workspace_id`,
`added_at`, `added_by`, `agents`, `bindings`, `capabilities`, `connection`.

### `winter hub runner list`

The fleet registry — every added runner, oldest first: its id, name, connection and paused state. A runner added but
never registered shows as never-connected. Excludes a retired runner unless --all.

```text
winter hub runner list [--all] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--all`: Include retired runners, marked.

**HTTP:** `GET /api/runners`. Success: 200 · object with `runners`.

### `winter hub runner next`

The chunk RUNNER_ID reaches for next, and each chunk it passes on the way with its urgency and why — the hub's best
account from what it holds of the runner, not a promise of what the runner claims.

```text
winter hub runner next RUNNER_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/runners/{runner_id}/next-claim`. Success: 200 · object with `held_at`, `if_holding`, `next`,
`passed`, `passed_total`, `unserved`, `without_repository_targets`.

### `winter hub runner pause`

Pause runner RUNNER_ID — it stops claiming new work; in-flight chunks run on.

```text
winter hub runner pause RUNNER_ID [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/runners/{runner_id}/pause`. Success: 200 · object including `host_id`, `runner_id`, `workspace_id`,
`added_at`, `added_by`, `agents`, `bindings`, `capabilities`, `connection`.

### `winter hub runner reinstate`

Reinstate retired runner RUNNER_ID — it stays unenrolled; `enroll` it afresh.

```text
winter hub runner reinstate RUNNER_ID [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/runners/{runner_id}/reinstate`. Success: 200 · object including `host_id`, `runner_id`,
`workspace_id`, `added_at`, `added_by`, `agents`, `bindings`, `capabilities`, `connection`.

### `winter hub runner resume`

Resume paused runner RUNNER_ID — it claims work again on its next pull.

```text
winter hub runner resume RUNNER_ID [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/runners/{runner_id}/resume`. Success: 200 · object including `host_id`, `runner_id`,
`workspace_id`, `added_at`, `added_by`, `agents`, `bindings`, `capabilities`, `connection`.

### `winter hub runner retire`

Retire runner RUNNER_ID — revoke its token and refuse its claims and registrations. Refused while it holds chunks unless
--force, which releases them. Re-running finishes a partial release. Stop the runner process too: the hub refuses it
from here on.

```text
winter hub runner retire RUNNER_ID [--force] [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--force`: Release every chunk the runner still holds.
- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/runners/{runner_id}/retire`. Success: 200 · object with `released_chunk_ids`, `runner`.

### `winter hub runner revoke-token`

Revoke runner RUNNER_ID's token — it stays added, and is refused until re-enrolled.

```text
winter hub runner revoke-token RUNNER_ID [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/runners/{runner_id}/token-revocations`. Success: 201 · object with `runner`.

### `winter hub runner-host add`

Add a host under NAME; prints its hub-minted id and bearer token exactly once. The host stays never connected until it
first reports with that token. A name a live host already holds is refused.

```text
winter hub runner-host add NAME [--adopt RUNNER_ID]... [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--adopt`: A runner to place under the host (repeatable): refused when it is another tenant's, already under a host,
  or retired — and then no host is added.

**HTTP:** `POST /api/hosts`. Success: 201 · object with `adopted`, `host_id`, `host_name`, `token`.

**Result:** Only the issuance response contains the bearer. Do not replay after a lost response; a new enrollment would
rotate the credential.

### `winter hub runner-host adopt`

Place existing runners RUNNER_IDS under host HOST_ID, all or none. Refused for a runner of another tenant (as unknown),
one already under a host, and a retired one.

```text
winter hub runner-host adopt HOST_ID RUNNER_ID... [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `RUNNER_ID`: One or more, in order.
- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/hosts/{host_id}/adoptions`. Success: 200 · object including `host_id`, `added_at`, `added_by`,
`connection`, `enrolled`, `host_name`, `last_seen_at`, `online`, `redirect_uris`.

### `winter hub runner-host enroll`

Issue host HOST_ID a new bearer token; prints the plaintext exactly once. The previous token stops working immediately.
Refused when HOST_ID is unknown or retired.

```text
winter hub runner-host enroll HOST_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/hosts/{host_id}/enrollments`. Success: 201 · object with `host_id`, `token`.

**Result:** Only the issuance response contains the bearer. Do not replay after a lost response; a new enrollment would
rotate the credential.

### `winter hub runner-host get`

One host's connection, reported facts and runners, by HOST_ID — symmetric with `runner-host list`.

```text
winter hub runner-host get HOST_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/hosts/{host_id}`. Success: 200 · object including `host_id`, `added_at`, `added_by`, `connection`,
`enrolled`, `host_name`, `last_seen_at`, `online`, `redirect_uris`.

### `winter hub runner-host list`

The host registry — every added host, oldest first: its id, name, connection and runner count. A host added but never
reported shows as never-connected. Excludes a retired host unless --all.

```text
winter hub runner-host list [--all] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--all`: Include retired hosts, marked.

**HTTP:** `GET /api/hosts`. Success: 200 · object with `hosts`.

### `winter hub runner-host release`

Return runners RUNNER_IDS under host HOST_ID to standing alone, keeping their ids and tokens. A registered host then
halts each one, as a runner the hub no longer holds under it.

```text
winter hub runner-host release HOST_ID RUNNER_ID... [--by ACTOR] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `RUNNER_ID`: One or more, in order.
- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/hosts/{host_id}/releases`. Success: 200 · object including `host_id`, `added_at`, `added_by`,
`connection`, `enrolled`, `host_name`, `last_seen_at`, `online`, `redirect_uris`.

### `winter hub runner-host retire`

Retire host HOST_ID — revoke its token and retire every runner under it. Refused while any of them holds chunks unless
--force, which releases them. Re-running finishes a partial retirement. Stop the host process too: the hub refuses it
from here on.

```text
winter hub runner-host retire HOST_ID [--force] [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--force`: Release every chunk the runners under the host hold.
- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/hosts/{host_id}/retire`. Success: 200 · object with `host`, `released_chunk_ids`.

### `winter hub runner-host revoke-token`

Revoke host HOST_ID's token and issue none — it stays added, and is refused until `enroll` issues a new one.

```text
winter hub runner-host revoke-token HOST_ID [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/hosts/{host_id}/token-revocations`. Success: 201 · object with `host`.

## Flows

| Operation                              | Request and projection                                                                                                                   |
| -------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Runner add                             | Send `name`, optional ordered `projects` and optional `host_id`. Apply `decision:fleet-cli-parity/refusal-identity` even without a host. |
| Host add                               | Send `name` and `adopt`, an ordered array even when empty. Report any `adopted` IDs.                                                     |
| Both lists                             | Only `--all` sends `include_retired=true`. Keep the `runners` or `hosts` envelope in JSON.                                               |
| Enroll                                 | Bodyless POST. Only runner enrollment needs a preliminary GET.                                                                           |
| Pause, resume, reinstate, revoke-token | Send `{}`. For pause/resume report `hub_paused` and, if `locally_paused`, point to `winter runner start`.                                |
| Both retirements                       | Send `force` as a boolean, default false. Report released chunk IDs when present.                                                        |

In text, runner issuance prints the token on a line by itself with instructions for `winter runner token set --runner`
(name on add, ID on enroll). Form the legacy variable by appending the uppercased runner name to `BZ_HUB_TOKEN_`,
replacing each character outside `[A-Z0-9]` in that name with `_`. Host issuance prints `BZ_HOST_TOKEN=TOKEN`. Never
write either assignment.

`runner next` prints the preparing-at-targets scenario then `without_repository_targets` or `not reported by this hub`.
For each show the next position, chunk and urgency or nothing eligible, each passed chunk and reason, then the positive
difference between `passed_total` and listed rows. Include excluded counts on the alternative and the first prerequisite
plus the additional blocker count on blocked rows.

The host owns a collection of runner registrations. Adoption and release send one `runner_ids` array. Do not split a
refused batch into individual changes. Revocation leaves a registration without a working token. Reinstatement restores
eligibility for enrollment, not the previous token. A Hub pause is independent of a local runner pause.
