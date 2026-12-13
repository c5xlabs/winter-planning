# Maintain graphs and scheduled work

## Interfaces

`product:automation-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved bearer
for that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`. With no
selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body unless a
command specifies a projection or document format. Warnings go to stderr. A route with `[projects/{project}/]` includes
that segment only when a project is selected.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub graph mint - --tenant "$TENANT" --json < review.yaml
```

### `winter hub graph enable`

Re-enable a retired GRAPH_ID: its name resolves to it again when it is that name's newest mint.

```text
winter hub graph enable GRAPH_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/graphs/{graph_id}/enable`. Success: 202 · object with `artifacts`, `definition_yaml`, `edges`,
`enabled`, `entry_node_id`, `follow_latest`, `graph_id`, `name`, `nodes`, `retired`, `sessions`, `warnings`.

### `winter hub graph follow-latest`

Set GRAPH_ID's follow-latest policy: true, false, or inherit. With the policy on, a chunk on this mint moves to the
newest enabled mint of the same *name* at its next transition. `inherit`, every mint's default, follows the hub's own
setting.

```text
winter hub graph follow-latest GRAPH_ID VALUE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `VALUE`: Choose one of `true`, `false`, `inherit`.

**HTTP:** `PATCH /api/graphs/{graph_id}`. Success: 200 · object with `artifacts`, `definition_yaml`, `edges`, `enabled`,
`entry_node_id`, `follow_latest`, `graph_id`, `name`, `nodes`, `retired`, `sessions`, `warnings`.

**Result:** Map `true`, `false` and `inherit` to JSON true, false and null in `follow_latest`.

### `winter hub graph get`

One graph's full reified definition — session pools, nodes, and edges.

```text
winter hub graph get GRAPH_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/graphs/{graph_id}`. Success: 200 · object with `artifacts`, `definition_yaml`, `edges`, `enabled`,
`entry_node_id`, `follow_latest`, `graph_id`, `name`, `nodes`, `retired`, `sessions`, `warnings`.

### `winter hub graph list`

List every minted graph, newest first — name, graph_id, effective, retired.

```text
winter hub graph list [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/graphs`. Success: 200 · array of records with `created_at`, `effective`, `entry_node_id`,
`graph_id`, `lifecycle`, `name`, `retired`.

### `winter hub graph mint`

Mint a graph from PATH's definition; PATH may be '-' to read stdin. A file PATH is decoded by extension (.yaml, .yml,
.json, .toml; else refused); YAML is strict — a duplicate key is an error, 'yes' or a date stays a string. It inlines
file references relative to its own directory: a 'prompt' only when it reads as a path, every 'artifacts:' value always.
Stdin is sent as is. Refusal lists every error.

```text
winter hub graph mint PATH [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/graphs`. Success: 201 · object with `artifacts`, `definition_yaml`, `edges`, `enabled`,
`entry_node_id`, `follow_latest`, `graph_id`, `name`, `nodes`, `retired`, `sessions`, `warnings`.

**Result:** Outside top-level `artifacts`, recursively inline `prompt` and `prompt_addendum` strings only when they
contain no newline and start with `./` or `../` or end in `.md`. Re-encode file input as YAML. Send `definition_yaml`.
Report invalid definitions with errors and warnings on stderr. On success text stdout includes `minted graph ID` then
`warning: MESSAGE` lines; JSON retains `warnings`.

### `winter hub graph retire`

Retire GRAPH_ID: its name no longer resolves to it; chunks already on it run on.

```text
winter hub graph retire GRAPH_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/graphs/{graph_id}/retire`. Success: 202 · object with `artifacts`, `definition_yaml`, `edges`,
`enabled`, `entry_node_id`, `follow_latest`, `graph_id`, `name`, `nodes`, `retired`, `sessions`, `warnings`.

### `winter hub graph sync`

Reconcile the Hub’s packaged graph definitions into all open tenants. Mint only changed definitions. Report each tenant
separately and exit nonzero for load or validation failure, unreadable stored definitions or a name whose every version
is retired.

```text
winter hub graph sync [--json] [--hub-url URL]
```

**HTTP:** `POST /api/admin/graphs/sync`. Success: 200 · object with `ok`, `tenants`.

**Result:** Send `{}`. Print the report even when `ok` is false, then diagnose reconciliation failure and exit 1.

### `winter hub scope create`

Mint SLUG, or no-op onto the existing scope of the same slug. A re-create never overwrites a stored description —
`scope edit` is the verb that changes it.

```text
winter hub scope create SLUG [--description DESCRIPTION] [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--description`: The scope's description. Default: empty text.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/[projects/{project}/]scopes`. Success: 201 · object with `created_at`, `description`, `project_id`,
`project_name`, `project_slug`, `retired`, `revision`, `slug`.

### `winter hub scope edit`

Change SLUG's stored description in place; never touches its slug.

```text
winter hub scope edit SLUG --description DESCRIPTION [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--description`: The scope's new description.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `PATCH /api/[projects/{project}/]scopes/{slug}`. Success: 200 · object with `created_at`, `description`,
`project_id`, `project_name`, `project_slug`, `retired`, `revision`, `slug`.

### `winter hub scope enable`

Re-enable a retired SLUG.

```text
winter hub scope enable SLUG [--by ACTOR] [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/[projects/{project}/]scopes/{slug}/enable`. Success: 202 · object with `created_at`, `description`,
`project_id`, `project_name`, `project_slug`, `retired`, `revision`, `slug`.

### `winter hub scope get`

Show SLUG's record — state, description, revision, and when it was created.

```text
winter hub scope get SLUG [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/[projects/{project}/]scopes/{slug}`. Success: 200 · object with `created_at`, `description`,
`project_id`, `project_name`, `project_slug`, `retired`, `revision`, `slug`.

### `winter hub scope list`

List every scope, newest first — slug, retired, description.

```text
winter hub scope list [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/scopes`. Success: 200 · array of records with `created_at`, `description`, `project_id`,
`project_name`, `project_slug`, `retired`, `revision`, `slug`.

### `winter hub scope retire`

Retire SLUG — a reversible brake; in-flight users of it are untouched.

```text
winter hub scope retire SLUG [--by ACTOR] [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/[projects/{project}/]scopes/{slug}/retire`. Success: 202 · object with `created_at`, `description`,
`project_id`, `project_name`, `project_slug`, `retired`, `revision`, `slug`.

### `winter hub routine create`

Mint a routine whose slug is NAME, running GRAPH_NAME with DEFAULT_SCOPE_SLUG's scope. NAME is the routine's slug — its
immutable lineage and handle; --name sets a display name that defaults to the slug. DEFAULT_SCOPE_SLUG mints a fresh
scope if unseen. GRAPH_NAME must resolve to an enabled graph.

```text
winter hub routine create NAME GRAPH_NAME DEFAULT_SCOPE_SLUG [--name NAME] [--model MODEL]... \
  [--effort EFFORT] [--harnesses HARNESSES]... [--default-urgency DEFAULT_URGENCY] [--project PROJECT] \
  [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The routine's display name; defaults to the slug.
- `--model`: The routine's default model preference. Repeatable and ORDERED — the first entry that resolves at session
  mint wins.
- `--effort`: The routine's default effort.
- `--harnesses`: The routine's default harness preference. Repeatable and ORDERED — the first entry that resolves at
  session mint wins.
- `--default-urgency`: The urgency a run of the routine takes when nothing above it names one, by id or slug; without
  one a run takes the tenant's default.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/[projects/{project}/]routines`. Success: 201 · object including `project_id`, `routine_id`, `name`,
`revision`, `slug`, `created_at`, `default_effort`, `default_harnesses`, `default_model`.

### `winter hub routine edit`

Change ROUTINE_ID's display name, graph, default scope, or model/effort/harnesses/urgency defaults; only the options
given change, and its slug never changes. A given --model or --harnesses replaces the whole ordered list.

```text
winter hub routine edit ROUTINE_ID [--name NAME] [--graph GRAPH] [--scope SCOPE] [--model MODEL]... \
  [--effort EFFORT] [--harnesses HARNESSES]... [--clear VALUE]... [--default-urgency DEFAULT_URGENCY] \
  [--clear-default-urgency] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The routine's display name.
- `--graph`: The routine's graph name.
- `--scope`: The routine's default scope slug.
- `--model`: The routine's default model preference. Repeatable and ORDERED — the first entry that resolves at session
  mint wins.
- `--effort`: The routine's default effort.
- `--harnesses`: The routine's default harness preference. Repeatable and ORDERED — the first entry that resolves at
  session mint wins.
- `--clear`: Clear a default back to unset; repeatable. Choose one of `model`, `effort`, `harnesses`.
- `--default-urgency`: The urgency a run of the routine takes when nothing above it names one, by id or slug; without
  one a run takes the tenant's default.
- `--clear-default-urgency`: Clear the routine's default urgency, so a run takes the tenant's default.

**HTTP:** `PATCH /api/routines/{routine_id}`. Success: 200 · object including `project_id`, `routine_id`, `name`,
`revision`, `slug`, `created_at`, `default_effort`, `default_harnesses`, `default_model`.

### `winter hub routine enable`

Re-enable a retired routine NAME (its slug).

```text
winter hub routine enable NAME [--by ACTOR] [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/routines/{routine_id}/enable`. Success: 202 · object including `project_id`, `routine_id`, `name`,
`revision`, `slug`, `created_at`, `default_effort`, `default_harnesses`, `default_model`.

### `winter hub routine get`

One routine's whole record — slug, name, graph, default scope, model/effort defaults, and its linked scopes.

```text
winter hub routine get ROUTINE_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/routines/{routine_id}` → `GET /api/routines/{routine_id}/scopes`.

**Result:** Append the returned `scopes` to the routine before printing.

### `winter hub routine list`

List every routine, newest first — routine_id, slug, name, graph, default scope. Excludes a retired routine unless
--include-retired.

```text
winter hub routine list [--include-retired] [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--include-retired`: Include retired routines.
- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/routines`. Success: 200 · array of records including `project_id`, `routine_id`, `name`, `revision`,
`slug`, `created_at`, `default_effort`, `default_harnesses`, `default_model`.

### `winter hub routine proposal-counts`

NAME's garden-proposal counts over --since/--until, split into open/passed/ accepted-with-item/accepted-without-item per
class, with created as their sum; omit NAME to see every routine's rows at once.

```text
winter hub routine proposal-counts [NAME] --since TIME --until TIME [--origin VALUE] [--project PROJECT] \
  [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--origin`: Narrow to one origin. Choose one of `routine-run`, `operator`.
- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/routines/proposal-counts`. Success: 200 · object with `origin`, `routine`, `rows`, `since`, `until`.

### `winter hub routine retire`

Retire routine NAME (its slug) — a reversible brake; in-flight runs are untouched.

```text
winter hub routine retire NAME [--by ACTOR] [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/routines/{routine_id}/retire`. Success: 202 · object including `project_id`, `routine_id`, `name`,
`revision`, `slug`, `created_at`, `default_effort`, `default_harnesses`, `default_model`.

### `winter hub routine run`

Create a work item from routine NAME (its slug) and a chunk carrying it. The chunk stays not ready until
`winter hub chunk promote`. Refused when the routine is retired or `--scope` is not linked to it.

```text
winter hub routine run NAME [--scope SCOPE] [--mode VALUE] [--note NOTE] [--urgency URGENCY] \
  [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--scope`: Override the routine's default scope slug — must already be linked into the routine's own set.
- `--mode`: Delta downgrades to full when the routine/scope pair has recorded no baseline. Choose one of `full`,
  `delta`. Default: `full`.
- `--note`: A note appended to the run's charge as a "This run" section.
- `--urgency`: The urgency the run's chunk takes, by id or slug, over the routine's default for this run alone.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/routines/{routine_id}/run`. Success: 201 · object with `baseline_finding_set_id`,
`baseline_revisions`, `body`, `chunk_id`, `created_at`, `downgraded`, `effective_mode`, `ref`, `routine_name`,
`scope_slug`, `source`, `title`.

### `winter hub routine scope add`

Link SCOPE_SLUG into ROUTINE_ID's scope set; linking a linked scope changes nothing. Refused when ROUTINE_ID or
SCOPE_SLUG is unknown, or SCOPE_SLUG is malformed.

```text
winter hub routine scope add ROUTINE_ID SCOPE_SLUG [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `PUT /api/routines/{routine_id}/scopes/{scope_slug}`. Success: 204.

### `winter hub routine scope remove`

Unlink SCOPE_SLUG from ROUTINE_ID's scope set; unlinking an unlinked scope changes nothing. Refused when ROUTINE_ID or
SCOPE_SLUG is unknown, SCOPE_SLUG is malformed, or it is ROUTINE_ID's default scope, which always stays linked.

```text
winter hub routine scope remove ROUTINE_ID SCOPE_SLUG [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `DELETE /api/routines/{routine_id}/scopes/{scope_slug}`. Success: 204.

### `winter hub routine sweeps`

Show when routine NAME last swept each of its scopes, and its measurements over --since/--until.

```text
winter hub routine sweeps NAME --since TIME --until TIME [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `GET /api/routines/{routine_id}/sweeps`. Success: 200 · object with `last_swept`, `measurements`,
`routine_name`, `since`, `until`.

### `winter hub routine trend`

NAME's finding inflow-against-outflow over --since/--until: per-period created and per-kind exit counts, the
outflow/withdrawn roll-ups, and the introduced-age cut against --introduced-boundary.

```text
winter hub routine trend NAME --since TIME --until TIME --introduced-boundary TIME [--period-days N] \
  [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--introduced-boundary`: The recent/older cut, in local time — a created finding's own introduced instant, not this
  window's.
- `--period-days`: Each period's width, in days (default 7). Integer.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `GET /api/routines/trend`. Success: 200 · object with `age`, `period_days`, `periods`, `routine_name`,
`since`, `until`.

### `winter hub cadence chore add`

Add chore KEY to cadence SLUG, running --routine over its default scope unless --scope or --all-scopes.

```text
winter hub cadence chore add SLUG KEY --routine ROUTINE [--scope SCOPE]... [--all-scopes] [--mode VALUE] \
  [--note NOTE] [--hold] [--urgency URGENCY] [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--routine`: The routine the chore runs, by slug.
- `--scope`: Run over this scope slug; repeatable.
- `--all-scopes`: Run over every scope linked to the routine.
- `--mode`: The run mode; full when unstated. Choose one of `full`, `delta`.
- `--note`: A note each run's charge carries.
- `--hold`: Leave each minted chunk not ready rather than promoting it.
- `--urgency`: The urgency the chore's runs take over its routine's default, by id or slug; without one they take the
  routine's.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `PATCH /api/cadences/{cadence_id}`. Success: 200 · object including `cadence_id`, `project_id`, `name`,
`revision`, `slug`, `anchor`, `attention`, `chores`, `created_at`.

### `winter hub cadence chore edit`

Change chore KEY of cadence SLUG; only the options given change, and the chore keeps its id.

```text
winter hub cadence chore edit SLUG KEY [--routine ROUTINE] [--scope SCOPE]... [--all-scopes] \
  [--default-scope] [--mode VALUE] [--note NOTE] [--hold|--promote] [--urgency URGENCY] [--clear-urgency] \
  [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--routine`: The routine the chore runs, by slug.
- `--scope`: Run over this scope slug; repeatable.
- `--all-scopes`: Run over every scope linked to the routine.
- `--default-scope`: Run over the routine's default scope.
- `--mode`: The run mode. Choose one of `full`, `delta`.
- `--note`: A note each run's charge carries.
- `--hold / --promote`: Leave each minted chunk not ready, or promote it.
- `--urgency`: The urgency the chore's runs take over its routine's default, by id or slug; without one they take the
  routine's.
- `--clear-urgency`: Clear the chore's urgency, so its runs take the routine's.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `PATCH /api/cadences/{cadence_id}`. Success: 200 · object including `cadence_id`, `project_id`, `name`,
`revision`, `slug`, `anchor`, `attention`, `chores`, `created_at`.

### `winter hub cadence chore remove`

Remove chore KEY from cadence SLUG; adding the key back later mints a new chore.

```text
winter hub cadence chore remove SLUG KEY [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `PATCH /api/cadences/{cadence_id}`. Success: 200 · object including `cadence_id`, `project_id`, `name`,
`revision`, `slug`, `anchor`, `attention`, `chores`, `created_at`.

### `winter hub cadence create`

Create a cadence whose slug is SLUG, with no chores yet; it states a schedule, a spacing, or both. SLUG is the cadence's
immutable handle within its project.

```text
winter hub cadence create SLUG [--name NAME] [--cron CRON] [--zone ZONE] [--spacing SPACING] \
  [--anchor VALUE] [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The cadence's display name; defaults to the slug.
- `--cron`: A five-field cron expression, read as wall-clock time in --zone.
- `--zone`: The IANA time zone --cron is read in.
- `--spacing`: The least time between an errand's runs: a whole number and m, h, or d.
- `--anchor`: What --spacing counts from; started when unstated. Choose one of `scheduled`, `started`, `finished`.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/projects/{project}/cadences`. Success: 201 · object including `cadence_id`, `project_id`, `name`,
`revision`, `slug`, `anchor`, `attention`, `chores`, `created_at`.

**Result:** Supply `--cron` and `--zone` together, `--spacing`, or both forms. Wrap cron and zone in `schedule`. Omit
absent keys and print the created slug and cadence ID.

### `winter hub cadence edit`

Change cadence SLUG's name, schedule, spacing, or anchor; only the options given change, and its slug never changes.

```text
winter hub cadence edit SLUG [--name NAME] [--cron CRON] [--zone ZONE] [--no-schedule] [--spacing SPACING] \
  [--anchor VALUE] [--no-spacing] [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The cadence's display name.
- `--cron`: A five-field cron expression; the stored zone is kept unless --zone.
- `--zone`: The IANA time zone; the stored cron is kept unless --cron.
- `--no-schedule`: Clear the schedule.
- `--spacing`: The least time between an errand's runs: a whole number and m, h, or d.
- `--anchor`: What the spacing counts from. Choose one of `scheduled`, `started`, `finished`.
- `--no-spacing`: Clear the spacing, and the anchor with it.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `PATCH /api/cadences/{cadence_id}`. Success: 200 · object including `cadence_id`, `project_id`, `name`,
`revision`, `slug`, `anchor`, `attention`, `chores`, `created_at`.

**Result:** Fill an omitted cron or zone from the stored schedule; a new schedule requires both. Do not combine
`--no-schedule` with cron or zone, or `--no-spacing` with spacing or anchor. Reject an empty edit.

### `winter hub cadence enable`

Re-enable a retired cadence SLUG.

```text
winter hub cadence enable SLUG [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.
- `--by ACTOR` (legacy callers only): accept the old actor argument. The authenticated session determines attribution on
  current Hubs; do not send a caller override.

**HTTP:** `POST /api/cadences/{cadence_id}/enable`. Success: 202 · object including `cadence_id`, `project_id`, `name`,
`revision`, `slug`, `anchor`, `attention`, `chores`, `created_at`.

### `winter hub cadence errands`

Cadence SLUG's errands — each chore over each scope — with its state, its last run, and when it is next due. A due
errand mints on the next pass; due_at is empty while an errand is running or stopped.

```text
winter hub cadence errands SLUG [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `GET /api/cadences/{cadence_id}/errands`. Success: 200 · array of records with `attention`, `chore`, `due_at`,
`last_run`, `scope`, `state`.

### `winter hub cadence get`

Look up SLUG among all cadences of the selected project, including retired ones. Print its schedule, spacing, chores
with IDs and any conditions needing attention. Fail if the slug is missing.

```text
winter hub cadence get SLUG [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/cadences`. Success: 200 · array of records including `cadence_id`, `project_id`, `name`, `revision`,
`slug`, `anchor`, `attention`, `chores`, `created_at`.

**Result:** With `--json`, emit the matching row rather than the collection.

### `winter hub cadence list`

List every cadence — its id, slug, name, rhythm, chore count, and attention. Excludes a retired cadence unless
--include-retired.

```text
winter hub cadence list [--include-retired] [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--include-retired`: Include retired cadences.
- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/cadences`. Success: 200 · array of records including `cadence_id`, `project_id`, `name`, `revision`,
`slug`, `anchor`, `attention`, `chores`, `created_at`.

### `winter hub cadence retire`

Retire cadence SLUG — a reversible brake: a retired cadence mints nothing.

```text
winter hub cadence retire SLUG [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.
- `--by ACTOR` (legacy callers only): accept the old actor argument. The authenticated session determines attribution on
  current Hubs; do not send a caller override.

**HTTP:** `POST /api/cadences/{cadence_id}/retire`. Success: 202 · object including `cadence_id`, `project_id`, `name`,
`revision`, `slug`, `anchor`, `attention`, `chores`, `created_at`.

## Flows

For chore edits select at most one of `--all-scopes`, a named `--scope` selection and `--default-scope`. Reject
`--urgency` with `--clear-urgency`. For routine edits do not set and clear the same field in one invocation. Reject an
edit with no changes. Legacy callers may give `--by ACTOR` to cadence retire or enable; the current Hub receives an
empty object and attributes the action to the authenticated user.

### Graph, scope and routine writes

| Operation           | Body or projection                                                                                                                                                                                       |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Enable and retire   | `{}` for graphs, scopes, routines and cadences                                                                                                                                                           |
| Scope create / edit | `slug` and `description` on create, only `description` on edit                                                                                                                                           |
| Routine create      | `slug` from NAME, `graph_name`, `default_scope_slug`, `default_model` and `default_harnesses` (ordered arrays, default empty), `default_effort` (default null); omit absent `name` and `default_urgency` |
| Routine edit        | Same field mapping except slug. Only supplied fields. Clear model or harnesses to `[]`, effort or urgency to null. Repeated clears of the same field conflict.                                           |
| Scope add / remove  | Bodyless; synthesize JSON `{"routine_id":"ID","scope_slug":"SLUG"}` from the arguments after 204.                                                                                                        |
| Routine run         | Send `scope_slug`, `mode`, `note` including nulls and optional `urgency`. Text reports minted chunk, effective mode, any downgrade and the promotion command.                                            |

For routine enable, retire, run and sweeps without `--project`, GET `/api/projects` and reject multiple projects. GET
`/api/routines?include_retired=true` with optional `project`, match `slug` and use its ID or fail before the target
operation. Sweeps sends `since` and `until`. Trend and proposal-counts instead send `routine` for NAME, UTC bounds and
optional `project`; trend adds `introduced_boundary` and `period_days`, counts adds optional `origin`. Routine and
cadence lists send `include_retired=true` only on request.

### Cadence and chore writes

For create or slug lookup without a project, GET `/api/projects` and require one row; use its `project_id`. Resolve a
slug with `GET /api/cadences?include_retired=true&project=PROJECT`. Use the matched `cadence_id` on errands, edits and
lifecycle actions. Every PATCH sends its `revision` as `If-Match`; stop on conflict. `--no-schedule` clears `schedule`
to null. `--no-spacing` clears both `spacing` and `anchor` to null.

Chore mutations PATCH the complete ordered `chores` array. Reconstruct existing entries from `key`, `routine`, `scopes`,
`mode`, `note`, `promote`, `urgency`; match by key, never send generated IDs. Append on add, replace in place on edit or
omit on remove. Fail a missing edit/remove key before PATCH. `scopes` is `"all"`, an ordered array or null for the
default. `promote` is the inverse of hold, true by default on add. Omit unspecified mode, note and urgency on add. On
edit preserve omitted fields and send null for cleared urgency.
