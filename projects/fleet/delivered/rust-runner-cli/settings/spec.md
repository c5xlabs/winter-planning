# Configure a live host and its workspaces

## Interfaces

`product:settings-parity`. `--dir DIRECTORY` selects HTTP over `DIRECTORY/host.sock` (default `BZ_RUNNER_DIR`, then
cwd). Where listed, `--runner-url URL` selects TCP (`BZ_RUNNER_URL`). Two explicit transport options conflict. Explicit
input beats environment, then default; an environment tie selects the socket. `--runner RUNNER` matches a name or ID
from `GET /api/host/runners`. Without it, a runner-scoped operation requires exactly one record. Never fall back to a
stopped store.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter runner settings apply host.toml --dry-run --dir "$HOST_DIR"
```

### `winter runner workspace create`

Create workspace ID from KEY=VALUE settings, each VALUE a TOML literal, named as its `[[workspace]]` table names them;
judged as the host file is at boot.

```text
winter runner workspace create ID [KEY=VALUE...] [--dir DIRECTORY]
```

- `KEY=VALUE`: Zero or more, in order. Parse each value as a TOML literal.

**HTTP:** `POST /api/host/workspaces`. Success: 200 · object with `max_environments`, `revision`, `settings`, `state`,
`workspace_id`.

**Result:** Report the key, action and revision. Distinguish no change from a new revision.

### `winter runner workspace edit`

Set each KEY=VALUE of workspace ID, each VALUE a TOML literal, and return each --unset KEY to its default; every other
setting stands. A retired record stays retired.

```text
winter runner workspace edit ID [KEY=VALUE...] [--unset KEY]... [--dir DIRECTORY]
```

- `KEY=VALUE`: Zero or more, in order. Parse each value as a TOML literal.
- `--unset`: Return KEY to its default; repeatable.

**HTTP:** `PATCH /api/host/workspaces/{workspace_id}`. Success: 200 · object with `max_environments`, `revision`,
`settings`, `state`, `workspace_id`.

**Result:** Report the key, action and revision. Distinguish no change from a new revision. Read the current revision
first and send it in `If-Match`; a stale edit fails.

### `winter runner workspace enable`

Reverse the retirement of workspace ID. Of an enabled one, writes nothing.

```text
winter runner workspace enable ID [--dir DIRECTORY]
```

**HTTP:** `POST /api/host/workspaces/{workspace_id}/enable`. Success: 200 · object with `max_environments`, `revision`,
`settings`, `state`, `workspace_id`.

**Result:** Report the key, action and revision. Distinguish no change from a new revision.

### `winter runner workspace get`

Print workspace ID, retired or not.

```text
winter runner workspace get ID [--dir DIRECTORY]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/host/workspaces/{workspace_id}`. Success: 200 · object with `max_environments`, `revision`,
`settings`, `state`, `workspace_id`.

**Result:** Print the selected host data as indented JSON.

### `winter runner workspace list`

List this host's workspaces; --retired lists the retired ones too.

```text
winter runner workspace list [--retired] [--dir DIRECTORY]
```

- `--retired`: Include retired records.

**HTTP:** `GET /api/host/workspaces`. Success: 200 · object with `items`.

**Result:** Print the selected host data as indented JSON.

### `winter runner workspace retire`

Retire workspace ID, keeping its record and history; the host stops serving it. Of a retired one, writes nothing.

```text
winter runner workspace retire ID [--dir DIRECTORY]
```

**HTTP:** `POST /api/host/workspaces/{workspace_id}/retire`. Success: 200 · object with `max_environments`, `revision`,
`settings`, `state`, `workspace_id`.

**Result:** Report the key, action and revision. Distinguish no change from a new revision.

### `winter runner subscription create`

Create subscription SLUG from KEY=VALUE settings, each VALUE a TOML literal, named as its `[[subscription]]` table names
them; judged as the host file is at boot.

```text
winter runner subscription create SLUG [KEY=VALUE...] [--dir DIRECTORY]
```

- `KEY=VALUE`: Zero or more, in order. Parse each value as a TOML literal.

**HTTP:** `POST /api/host/subscriptions`. Success: 200 · object including `name`, `revision`, `slug`, `state`,
`condition`, `miss_reason`, `ok`, `provider`, `renewal_attempted_at`.

**Result:** Report the key, action and revision. Distinguish no change from a new revision.

### `winter runner subscription edit`

Set each KEY=VALUE of subscription SLUG, each VALUE a TOML literal, and return each --unset KEY to its default; every
other setting stands. A retired record stays retired.

```text
winter runner subscription edit SLUG [KEY=VALUE...] [--unset KEY]... [--dir DIRECTORY]
```

- `KEY=VALUE`: Zero or more, in order. Parse each value as a TOML literal.
- `--unset`: Return KEY to its default; repeatable.

**HTTP:** `PATCH /api/host/subscriptions/{slug}`. Success: 200 · object including `name`, `revision`, `slug`, `state`,
`condition`, `miss_reason`, `ok`, `provider`, `renewal_attempted_at`.

**Result:** Report the key, action and revision. Distinguish no change from a new revision. Read the current revision
first and send it in `If-Match`; a stale edit fails.

### `winter runner subscription enable`

Reverse the retirement of subscription SLUG. Of an enabled one, writes nothing.

```text
winter runner subscription enable SLUG [--dir DIRECTORY]
```

**HTTP:** `POST /api/host/subscriptions/{slug}/enable`. Success: 200 · object including `name`, `revision`, `slug`,
`state`, `condition`, `miss_reason`, `ok`, `provider`, `renewal_attempted_at`.

**Result:** Report the key, action and revision. Distinguish no change from a new revision.

### `winter runner subscription get`

Print subscription SLUG, retired or not.

```text
winter runner subscription get SLUG [--dir DIRECTORY]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/host/subscriptions/{slug}`. Success: 200 · object including `name`, `revision`, `slug`, `state`,
`condition`, `miss_reason`, `ok`, `provider`, `renewal_attempted_at`.

**Result:** Print the selected host data as indented JSON.

### `winter runner subscription list`

List this host's subscriptions; --retired lists the retired ones too.

```text
winter runner subscription list [--retired] [--dir DIRECTORY]
```

- `--retired`: Include retired records.

**HTTP:** `GET /api/host/subscriptions`. Success: 200 · object with `items`.

**Result:** Print the selected host data as indented JSON.

### `winter runner subscription retire`

Retire subscription SLUG, keeping its record and history; the host stops serving it. Of a retired one, writes nothing.

```text
winter runner subscription retire SLUG [--dir DIRECTORY]
```

**HTTP:** `POST /api/host/subscriptions/{slug}/retire`. Success: 200 · object including `name`, `revision`, `slug`,
`state`, `condition`, `miss_reason`, `ok`, `provider`, `renewal_attempted_at`.

**Result:** Report the key, action and revision. Distinguish no change from a new revision.

### `winter runner settings apply`

Apply a host settings document FILE, shaped like blizzard-host.toml, to the host whole.

```text
winter runner settings apply FILE [--dry-run] [--dir DIRECTORY] [--runner-url URL]
```

- `--dry-run`: Show what would change and write nothing.

**HTTP:** `POST /api/host/settings/apply`. Success: 200 · object with `apply_id`, `dry_run`, `outcomes`.

**Result:** Parse the host TOML file before sending. Send the document once, adding `dry_run=true` only for preview.
Print the returned outcome as JSON.

### `winter runner settings changes`

Read the settings change history.

```text
winter runner settings changes [--host] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--host`: The host's own settings record, not a runner's.

**HTTP:** Host: `GET /api/host/settings/changes`. Runner: `GET /runners/{runner_id}/api/settings/changes`.

**Result:** Return the first page as JSON with `changes` and `next_before`. Do not follow the continuation.

### `winter runner settings export`

Print the host settings document, every entry not at its default, as TOML that applies back unchanged.

```text
winter runner settings export [--dir DIRECTORY] [--runner-url URL]
```

**HTTP:** `GET /api/host/settings/export`. Success: 200.

**Result:** Decode the JSON document and serialize it as TOML on stdout with no added status line or newline.

### `winter runner settings get`

Read the settings view, or one KEY.

```text
winter runner settings get [KEY] [--host] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--host`: The host's own settings record, not a runner's.

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** Host: `GET /api/host/settings`. Runner: `GET /runners/{runner_id}/api/settings`.

**Result:** Without KEY return the whole view (`settings`, `settings_error`, `in_force`, `revision`), including a
reported settings error. With KEY fail on `settings_error` or missing key, otherwise print the matching raw row.

### `winter runner settings set`

Set KEY to VALUE, a TOML literal (including inline tables and lists).

```text
winter runner settings set KEY VALUE [--host] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--host`: The host's own settings record, not a runner's.

**HTTP:** Host: `GET /api/host/settings` → `PATCH /api/host/settings`. Runner: `GET /runners/{runner_id}/api/settings` →
`PATCH /runners/{runner_id}/api/settings`.

**Result:** Parse VALUE as a TOML literal. Reject non-JSON values. PATCH `{"set":{"KEY":VALUE},"unset":[]}` with the
revision from GET as `If-Match`. Print the updated view as JSON.

### `winter runner settings unset`

Restore KEY to its default.

```text
winter runner settings unset KEY [--host] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--host`: The host's own settings record, not a runner's.

**HTTP:** Host: `GET /api/host/settings` → `PATCH /api/host/settings`. Runner: `GET /runners/{runner_id}/api/settings` →
`PATCH /runners/{runner_id}/api/settings`.

**Result:** PATCH `{"set":{},"unset":["KEY"]}` using the revision from GET as `If-Match`. Print the updated view as
JSON.

### `winter runner prompt install`

Read the named packaged sample and resolve the home workspace through the live host. Copy the sample to
`workspace-prompt.md` in the runtime root and update the workspace’s `prompt_file`. The host picks it up on its next
tick.

```text
winter runner prompt install NAME [--dir DIRECTORY] [--force] [--runner RUNNER]
```

- `--force`: Overwrite an existing workspace-prompt.md in the runtime root.

**HTTP:** `PATCH /api/host/workspaces/{workspace_id}`. Success: 200 · object with `max_environments`, `revision`,
`settings`, `state`, `workspace_id`.

### `winter runner prompt clear`

Reset the selected workspace’s `prompt`, `prompt_file` and `prompt_package` together. The host stops supplying a
standing prompt on its next tick.

```text
winter runner prompt clear [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

**HTTP:** With a runner URL, `DELETE /api/host/workspaces/{workspace_id}/prompt` → 200 with `prompt`, `source`. Without
a URL, use the workspace edit flow with all three prompt fields set to null.

## Flows

Split each assignment at the first `=`. Trim the key and parse the remainder as a TOML literal. For example,
`'name="Team account"'` is one shell argument containing a TOML string. A blank key, invalid literal or value that
cannot be represented in JSON fails before the write. With repeated keys the last assignment wins.

| Record       | Create                                                      | Editable fields                                                                                                                                                                            |
| ------------ | ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Workspace    | `id` from ID                                                | `root`, `provider`, `base_branch`, `prompt`, `prompt_file`, `prompt_package` (strings), `max_environments` (integer), `envs` (string list), `repo` (list of records with `name` and `url`) |
| Subscription | `slug` from SLUG, `name` and `provider` as required strings | `name`, `credentials_path`, `usage_api_base` (strings), `sample_interval_seconds` (integer). Provider cannot change after creation.                                                        |

Validate the flattened create or edit object before dispatch. `name` and `provider` on subscription creation are
required assignments in any order, not fixed positionals. Probe `GET /api/health` for 200 on the socket for workspace
and subscription operations. Encode the key as one URL segment. Only `--retired` sends `retired=true`. JSON output here
uses two-space indentation and unescaped Unicode.

On a record refusal name the running host and attempted action. Use the refusal message or `no reason given`, append
nonempty `errors` as JSON and the problem type in parentheses when present. Settings refusals instead name the verb, use
`Settings request refused` as fallback and append nonempty `errors` as JSON.

Create sends the identifier and typed fields in one object. Edit requires at least one assignment or `--unset KEY`.
Apply unsets last as JSON nulls; omit untouched keys. Read the keyed resource before PATCH and send its `revision` as
`If-Match`. For enable and retire, GET the keyed resource then POST without a body or `If-Match`. Compare the revision
before and after each edit or action to report a no-op. Missing revisions fail even after acceptance. Reject `--host`
together with `--runner` for settings.

With `--host`, target the host settings endpoint and do not select an individual runner. Read the revision at the same
scope before a conditional write. Reject a missing revision or a conflicting write.

Prompt operations select the configured runner in DIRECTORY, then GET `/api/host/workspaces`. Choose its first bound
active workspace or the first active workspace if none matches. Fail if none exists. Without a URL require a successful
socket health probe. A URL supplied through the environment also selects the DELETE form of clear, even when transport
precedence selects the socket.

For install validate the sample, select the workspace, then copy the text before any PATCH. A reinstall that already
references the destination first sets `prompt` to the text. Set `prompt_file` to the destination path in the final edit.
Each edit clears the other two fields with null, reads its own revision and reports its result. A failed edit leaves the
copy and any earlier edit in place. Print the installation confirmation only after the final edit succeeds.
