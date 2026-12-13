# Read evidence within an assigned run

## Interfaces

`product:worker-evidence-parity`. Use `BLIZZARD_RUNNER_URL` as the base URL. It already contains the runner prefix.
Substitute `BLIZZARD_LEASE_ID` for `{lease_id}` and pass `BLIZZARD_LEASE_TOKEN` as `X-Blizzard-Lease-Token`. No operator
session or target flags. GET timeout: 30 s; POST timeout: 5 s.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter runner analytics counts files --since 2026-01-01T00:00:00Z --limit 10
```

### `winter runner scope list`

List every scope (slug, description, retired) as JSON.

```text
winter runner scope list
```

**HTTP:** `GET /api/leases/{lease_id}/scopes`. Success: 200 · array of records with `created_at`, `description`,
`project_id`, `project_name`, `project_slug`, `retired`, `revision`, `slug`.

### `winter runner finding get`

Read one finding within the set this chunk's work items answer by FINDING_ID, as JSON — a key within the worker's own
brief, the way `artifact get NAME` is a key within its own node-step.

```text
winter runner finding get FINDING_ID
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/leases/{lease_id}/findings/{finding_id}`. Success: 200 · object including `finding_id`,
`project_id`, `raised_by_chunk_id`, `state`, `class`, `exit`, `first_observed_at`, `introduced`, `introduced_at`.

### `winter runner finding list`

List the findings the accepted, minted garden proposals behind this chunk's work items answer, as JSON.

```text
winter runner finding list
```

**HTTP:** `GET /api/leases/{lease_id}/findings`. Success: 200 · array of records including `finding_id`, `project_id`,
`raised_by_chunk_id`, `state`, `class`, `exit`, `first_observed_at`, `introduced`, `introduced_at`.

### `winter runner garden findings`

List this run's finding bucket as JSON — the routine's findings in every scope.

```text
winter runner garden findings
```

**HTTP:** `GET /api/leases/{lease_id}/garden/findings`. Success: 200 · array of records including `finding_id`,
`project_id`, `raised_by_chunk_id`, `state`, `class`, `exit`, `first_observed_at`, `introduced`, `introduced_at`.

### `winter runner garden proposals`

List this run's own routine's garden proposals as JSON, filtered by STATE — closed ones carry their closure and pass
reason.

```text
winter runner garden proposals [--state VALUE]
```

- `--state`: Which of the routine's proposals to list. Choose one of `open`, `closed`, `all`. Default: `open`.

**HTTP:** `GET /api/leases/{lease_id}/garden/proposals`. Success: 200 · array of records with `body`, `class`,
`closure`, `created_at`, `created_by`, `findings`, `origin`, `project_id`, `project_name`, `project_slug`,
`proposal_id`, `routine_name`, `title`.

### `winter runner analytics counts agent-types`

Occurrence counts by agent type over the window, as JSON.

```text
winter runner analytics counts agent-types --since TIME [--until TIME]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.

**HTTP:** `GET /api/leases/{lease_id}/analytics/counts/agent-types`. Success: 200 · object with `counts`.

### `winter runner analytics counts files`

File-read occurrence counts over the window, as JSON.

```text
winter runner analytics counts files --since TIME [--until TIME] [--limit N]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--limit`: Return only the N paths with the highest counts. Integer, `N>=1`.

**HTTP:** `GET /api/leases/{lease_id}/analytics/counts/files`. Success: 200 · object with `counts`.

### `winter runner analytics counts nodes`

Occurrence counts by node over the window, as JSON.

```text
winter runner analytics counts nodes --since TIME [--until TIME] [--by-name]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--by-name`: Fold each node's or graph's per-mint rows into one row per name; a node's key is `GRAPH/NODE`.

**HTTP:** `GET /api/leases/{lease_id}/analytics/counts/nodes`. Success: 200 · object with `counts`.

### `winter runner analytics counts skills`

Skill-invocation occurrence counts over the window, as JSON.

```text
winter runner analytics counts skills --since TIME [--until TIME]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.

**HTTP:** `GET /api/leases/{lease_id}/analytics/counts/skills`. Success: 200 · object with `counts`.

### `winter runner analytics spend graphs`

Usage/cost rollups by graph over the window, as JSON.

```text
winter runner analytics spend graphs --since TIME [--until TIME] [--by-name]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--by-name`: Fold each node's or graph's per-mint rows into one row per name; a node's key is `GRAPH/NODE`.

**HTTP:** `GET /api/leases/{lease_id}/analytics/spend/graphs`. Success: 200 · object with `spend`.

### `winter runner analytics spend nodes`

Usage/cost rollups by node over the window, as JSON.

```text
winter runner analytics spend nodes --since TIME [--until TIME] [--by-name]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--by-name`: Fold each node's or graph's per-mint rows into one row per name; a node's key is `GRAPH/NODE`.

**HTTP:** `GET /api/leases/{lease_id}/analytics/spend/nodes`. Success: 200 · object with `spend`.

## Flows

Use the injected lease for every read. Encode a finding ID as one URL segment. Convert window bounds to UTC; `since` is
inclusive and `until` exclusive. Send `since`, optional `until`, `by_name=true` only when requested and `limit` only
when specified. Always send `state` on garden proposals. Echo the JSON response text plus a newline, retaining the
`counts` or `spend` wrapper. A permission error is not an empty result.
