# Reconcile findings and proposals after a run

## Interfaces

`product:findings-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved bearer
for that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`. With no
selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body unless a
command specifies a projection or document format. Warnings go to stderr. Use the nested project route when `--project`
is given on create.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub finding list --project "$PROJECT" --include-gone --json
```

### `winter hub run get`

One run's full detail — identity, derived outcome, and, per finding set it delivered, the added/observed/gone entries
its own artifact published.

```text
winter hub run get CHUNK_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/runs/{chunk_id}`. Success: 200 · object with `cadence`, `chunk_id`, `escalation`, `mode`, `outcome`,
`project_id`, `project_name`, `project_slug`, `routine_name`, `scope_slug`, `sets`.

### `winter hub run list`

List every run minted in --since/--until, newest first — both default to the last 24 hours ending now.

```text
winter hub run list [--since TIME] [--until TIME] [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/runs`. Success: 200 · array of records with `cadence`, `chunk_id`, `delivered`, `escalation`,
`minted_at`, `mode`, `outcome`, `project_id`, `project_name`, `project_slug`, `routine_name`, `scope_slug`.

### `winter hub finding confirm-gone`

Confirm by hand that FINDING_IDS no longer reproduce.

```text
winter hub finding confirm-gone FINDING_ID... --note NOTE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `FINDING_ID`: One or more, in order.
- `--note`: How it was confirmed the finding no longer reproduces.

**HTTP:** `POST /api/findings/confirm-gone`. Success: 200 · array of records including `finding_id`, `project_id`,
`raised_by_chunk_id`, `state`, `class`, `exit`, `first_observed_at`, `introduced`, `introduced_at`.

### `winter hub finding get`

One finding's whole record.

```text
winter hub finding get FINDING_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/findings/{finding_id}`. Success: 200 · object including `finding_id`, `project_id`,
`raised_by_chunk_id`, `state`, `class`, `exit`, `facts`, `first_observed_at`, `introduced`.

### `winter hub finding list`

List findings — live only, unless --include-gone, which also surfaces every exited finding, not just a merely `gone`
one. --scope and --routine each narrow the list; with neither, it lists every finding.

```text
winter hub finding list [--routine ROUTINE] [--scope SCOPE] [--source VALUE] [--include-gone] \
  [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--routine`: Narrow to this routine's findings.
- `--scope`: Narrow to this scope.
- `--source`: Narrow to routine- or review-sourced findings; absent reads both. Choose one of `routine`, `review`.
- `--include-gone`: Also show every exited finding, not just a live one.
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `GET /api/findings`. Success: 200 · object with `findings`, `next_cursor`.

**Result:** `--json` emits the ordered array of records directly, without a page wrapper.

### `winter hub finding not-a-finding`

Withdraw FINDING_IDS as not findings.

```text
winter hub finding not-a-finding FINDING_ID... --note NOTE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `FINDING_ID`: One or more, in order.
- `--note`: Why FINDING_IDS are not findings.

**HTTP:** `POST /api/findings/not-a-finding`. Success: 200 · array of records including `finding_id`, `project_id`,
`raised_by_chunk_id`, `state`, `class`, `exit`, `first_observed_at`, `introduced`, `introduced_at`.

### `winter hub finding reopen`

Reopen FINDING_IDS, undoing whichever exit or gone fact was newest.

```text
winter hub finding reopen FINDING_ID... --note NOTE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `FINDING_ID`: One or more, in order.
- `--note`: Why FINDING_IDS are reopened.

**HTTP:** `POST /api/findings/reopen`. Success: 200 · array of records including `finding_id`, `project_id`,
`raised_by_chunk_id`, `state`, `class`, `exit`, `first_observed_at`, `introduced`, `introduced_at`.

### `winter hub finding resolve`

Resolve FINDING_IDS: the work that answers them has landed.

```text
winter hub finding resolve FINDING_ID... --note NOTE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `FINDING_ID`: One or more, in order.
- `--note`: Why the finding is resolved — the work that answered it.

**HTTP:** `POST /api/findings/resolve`. Success: 200 · array of records including `finding_id`, `project_id`,
`raised_by_chunk_id`, `state`, `class`, `exit`, `first_observed_at`, `introduced`, `introduced_at`.

### `winter hub finding supersede`

Withdraw FINDING_IDS as superseded by --by.

```text
winter hub finding supersede FINDING_ID... --by FINDING_ID --note NOTE [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `FINDING_ID`: One or more, in order.
- `--by`: The absorbing finding's id.
- `--note`: How FINDING_IDS fold into --by.

**HTTP:** `POST /api/findings/supersede`. Success: 200 · array of records including `finding_id`, `project_id`,
`raised_by_chunk_id`, `state`, `class`, `exit`, `first_observed_at`, `introduced`, `introduced_at`.

**Result:** Send the selected IDs as `finding_ids`, the reason as `note` and the absorbing finding ID as
`superseded_by`.

### `winter hub finding wont-fix`

Withdraw FINDING_IDS as won't-fix — the ground hasn't moved, they don't merit standing.

```text
winter hub finding wont-fix FINDING_ID... --note NOTE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `FINDING_ID`: One or more, in order.
- `--note`: Why FINDING_IDS won't be fixed.

**HTTP:** `POST /api/findings/wont-fix`. Success: 200 · array of records including `finding_id`, `project_id`,
`raised_by_chunk_id`, `state`, `class`, `exit`, `first_observed_at`, `introduced`, `introduced_at`.

### `winter hub garden-proposal accept`

Accept PROPOSAL_ID. Mints a linked hub work item from the proposal's body or --body-file, wrapped in the "Related
findings" template when it cites findings. --no-work-item records the decline, refused beside --body-file or --urgency.

```text
winter hub garden-proposal accept PROPOSAL_ID [--reason REASON] [--body-file PATH] [--no-work-item] \
  [--urgency URGENCY] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--reason`: Why the proposal is accepted.
- `--body-file`: Replace the proposal's own body, from a path or '-' for stdin, as the minted item's body (default: the
  proposal's own body).
- `--no-work-item`: Decline to mint a linked work item.
- `--urgency`: The urgency the minted item's chunk takes, by id or slug (default: the tenant's default urgency).

**HTTP:** `POST /api/garden-proposals/{proposal_id}/accept`. Success: 200 · object with `body`, `chunk_id`, `class`,
`closure`, `created_at`, `created_by`, `findings`, `origin`, `project_id`, `project_name`, `project_slug`,
`proposal_id`, `routine_name`, `title`.

**Result:** Set `mint_work_item` to the inverse of `--no-work-item`. Include only supplied reason, body and urgency. Do
not create a second work item client-side.

### `winter hub garden-proposal attach`

Link FINDING_IDS to PROPOSAL_ID. Works on either origin; refused once the proposal is passed or accepted.

```text
winter hub garden-proposal attach PROPOSAL_ID FINDING_ID... [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `FINDING_ID`: One or more, in order.

**HTTP:** `POST /api/garden-proposals/{proposal_id}/attach`. Success: 200 · object with `body`, `class`, `closure`,
`created_at`, `created_by`, `findings`, `origin`, `project_id`, `project_name`, `project_slug`, `proposal_id`,
`routine_name`, `title`.

### `winter hub garden-proposal create`

Author a fresh operator garden proposal, naming zero or more findings. --body-file may be '-' to read the body from
stdin. Carries no scope: a linked finding keeps its own.

```text
winter hub garden-proposal create --title TITLE --class CLASS --body-file PATH [--routine ROUTINE] \
  [--finding FINDING]... [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--title`: The proposal's title.
- `--class`: The deployment's own taxonomy class.
- `--body-file`: Path to the proposal's body, or '-' for stdin.
- `--routine`: An existing routine to name (optional).
- `--finding`: A finding id to link (repeatable).
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/[projects/{project}/]garden-proposals`. Success: 201 · object with `body`, `class`, `closure`,
`created_at`, `created_by`, `findings`, `origin`, `project_id`, `project_name`, `project_slug`, `proposal_id`,
`routine_name`, `title`.

### `winter hub garden-proposal detach`

Unlink FINDING_IDS from PROPOSAL_ID. Works on either origin; refused once the proposal is passed or accepted.

```text
winter hub garden-proposal detach PROPOSAL_ID FINDING_ID... [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `FINDING_ID`: One or more, in order.

**HTTP:** `POST /api/garden-proposals/{proposal_id}/detach`. Success: 200 · object with `body`, `class`, `closure`,
`created_at`, `created_by`, `findings`, `origin`, `project_id`, `project_name`, `project_slug`, `proposal_id`,
`routine_name`, `title`.

### `winter hub garden-proposal edit`

Edit PROPOSAL_ID in place — only the given fields change. Works on either origin; refused once the proposal is passed or
accepted.

```text
winter hub garden-proposal edit PROPOSAL_ID [--title TITLE] [--class CLASS] [--body-file PATH] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--title`: Replace the title.
- `--class`: Replace the class.
- `--body-file`: Replace the body from a path, or '-' for stdin.

**HTTP:** `PATCH /api/garden-proposals/{proposal_id}`. Success: 200 · object with `body`, `class`, `closure`,
`created_at`, `created_by`, `findings`, `origin`, `project_id`, `project_name`, `project_slug`, `proposal_id`,
`routine_name`, `title`.

### `winter hub garden-proposal get`

One garden proposal's whole record.

```text
winter hub garden-proposal get PROPOSAL_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/garden-proposals/{proposal_id}`. Success: 200 · object with `body`, `class`, `closure`,
`created_at`, `created_by`, `findings`, `origin`, `project_id`, `project_name`, `project_slug`, `proposal_id`,
`routine_name`, `title`.

### `winter hub garden-proposal list`

List every garden proposal, newest first.

```text
winter hub garden-proposal list [--origin VALUE] [--project PROJECT] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--origin`: Narrow to one origin. Choose one of `routine-run`, `operator`.
- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/garden-proposals`. Success: 200 · object with `next_cursor`, `proposals`.

**Result:** `--json` emits the ordered array of records directly, without a page wrapper.

### `winter hub garden-proposal pass`

Pass PROPOSAL_ID, recording REASON. Passing is not a dismissal — it is the note that stops a later run raising the same
response as though it were new.

```text
winter hub garden-proposal pass PROPOSAL_ID --reason REASON [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--reason`: Why the proposal is passed.

**HTTP:** `POST /api/garden-proposals/{proposal_id}/pass`. Success: 200 · object with `body`, `class`, `closure`,
`created_at`, `created_by`, `findings`, `origin`, `project_id`, `project_name`, `project_slug`, `proposal_id`,
`routine_name`, `title`.

## Flows

- Run lists send optional UTC `since`, `until` and `project`. Finding lists always send `include_gone=true|false` and
  optional `scope`, `routine`, `source`, `project`. Proposal lists send optional `origin`, `project`.
- For findings and proposals request `limit=1000`, pass `next_cursor` as `cursor` until null, and concatenate `findings`
  or `proposals` in order. Do not emit a partial array.
- Every finding disposition sends `finding_ids` and `note`. Proposal attach/detach instead send `findings`. Create sends
  `title`, `class`, `body`, `findings` (default `[]`) and optional `routine`. Edit sends only supplied `title`, `class`,
  `body`. Pass sends `reason`. On acceptance send any supplied body or urgency even with `--no-work-item`; the service
  judges the conflict.

A run is looked up by its chunk ID. A finding disposition is a batch operation: submit the entire selection together.
Linking or unlinking findings changes a proposal, not the underlying disposition. Accepting a proposal can create work;
passing one requires the stated reason. Do not repeat an acceptance after a lost response.
