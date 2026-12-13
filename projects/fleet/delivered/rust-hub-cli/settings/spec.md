# Apply configuration and priority policy

## Interfaces

`product:settings-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved bearer
for that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`. With no
selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body unless a
command specifies a projection or document format. Warnings go to stderr.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub config apply fleet.toml --dry-run --tenant "$TENANT" --json
```

### `winter hub settings changes`

List the tenant settings' changes newest first — the rows `config changes --kind tenant_settings` prints.

```text
winter hub settings changes [--all] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--all`: Print every change rather than the newest page.

**HTTP:** `GET /api/config/changes`. Success: 200 · object with `changes`, `next_before`, `total`.

**Result:** Emit `{"changes":[...]}` for JSON. With `--all`, follow each `next_before` as `before` until exhausted.

### `winter hub settings get`

Print every tenant setting, or the row of KEY. `default_urgency` is what every new chunk takes when nothing names
another.

```text
winter hub settings get [KEY] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/settings`. Success: 200 · object with `default_urgency`, `revision`, `updated_at`, `updated_by`.

**Result:** Without KEY return the settings record. For `default_urgency` return
`{"key":"default_urgency","value":"SLUG"}` in JSON. Reject other keys.

### `winter hub settings set`

Set KEY to VALUE. No chunk moves; a new default decides only what is minted from then on.

```text
winter hub settings set KEY VALUE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/settings` → `PATCH /api/settings`.

**Result:** Accept only `default_urgency`. Read the current revision, then send `{"default_urgency":"SLUG"}` with
`If-Match`. Return the same key/value projection as keyed get, using the response's `default_urgency.slug`.

### `winter hub settings unset`

Reject the operation locally (exit 2, no HTTP). A tenant must have a live default urgency. Set `default_urgency` to
another live slug instead.

```text
winter hub settings unset KEY [--json] [--tenant TENANT_ID] [--hub-url URL]
```

### `winter hub admin settings apply`

Apply a settings document FILE.

```text
winter hub admin settings apply FILE [--dry-run] [--json] [--hub-url URL]
```

- `--dry-run`: Show what would change and write nothing.

**HTTP:** `POST /api/admin/settings/apply`. Success: 200 · object with `apply_id`, `dry_run`, `outcomes`, `warnings`.

### `winter hub admin settings changes`

List settings changes, newest first.

```text
winter hub admin settings changes [--all] [--json] [--hub-url URL]
```

- `--all`: Print every change rather than the newest page.

**HTTP:** `GET /api/admin/settings/changes`. Success: 200 · object with `changes`, `next_before`.

**Result:** Emit `{"changes":[...]}` for JSON. With `--all`, follow each `next_before` as `before` until exhausted.

### `winter hub admin settings export`

Export the settings document as TOML (or JSON with --json).

```text
winter hub admin settings export [--json] [--hub-url URL]
```

**HTTP:** `GET /api/admin/settings/export`. Success: 200.

### `winter hub admin settings get`

Show all settings, or the row for KEY.

```text
winter hub admin settings get [KEY] [--json] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/admin/settings`. Success: 200 · object with `revision`, `settings`.

**Result:** Omit KEY for the full view or select the row with that key. Fail on an unknown key.

### `winter hub admin settings set`

Set KEY to VALUE, a TOML value.

```text
winter hub admin settings set KEY VALUE [--json] [--hub-url URL]
```

**HTTP:** `GET /api/admin/settings` → `PATCH /api/admin/settings`.

**Result:** Read the revision first and PATCH with `If-Match`. Parse the TOML literal into the `set` map.

### `winter hub admin settings unset`

Return KEY to its default.

```text
winter hub admin settings unset KEY [--json] [--hub-url URL]
```

**HTTP:** `GET /api/admin/settings` → `PATCH /api/admin/settings`.

**Result:** Read the revision first and PATCH with `If-Match`. Pass the key in the `unset` array.

### `winter hub config apply`

Apply the declarative document FILE (.yaml, .yml, .json or .toml) in one transaction. Creates, edits or enables declared
records; omitted records stay unchanged. A refusal writes nothing. --dry-run prints the outcome without writing.

```text
winter hub config apply FILE [--dry-run] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--dry-run`: Show what would change and write nothing.

**HTTP:** `POST /api/config/apply`. Success: 200 · object with `apply_id`, `dry_run`, `outcomes`, `warnings`.

### `winter hub config export`

Print every active work source, repository and secret name as a document that applies back unchanged. Retired records
are left out, since applying one would enable it. The hub exports version 2 or 3 — version 3 declares credentials, and
names the one each work source and repository acts with — and refuses version 1.

```text
winter hub config export [--version VALUE] [--format VALUE] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--version`: Configuration document version to print. Choose one of `1`, `2`, `3`. Default: `2`.
- `--format`: The document format to print. Choose one of `yaml`, `json`. Default: `yaml`.

**HTTP:** `GET /api/config/export`. Success: 200.

**Result:** Choose the serializer with `--format`, not `--json`. Write the document directly to stdout, without a status
line.

### `winter hub config changes`

List configuration changes newest first — who changed which record, through which door, and what. Shows the newest page
unless --all. A secret's value never appears.

```text
winter hub config changes [--kind VALUE] [--key KEY] [--all] [--project PROJECT] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--kind`: Only changes to this kind of record. Choose one of `work_source`, `repository`, `forge`, `credential`,
  `secret`, `scope`, `routine`, `project`, `urgency`, `urgency_order`, `tenant_settings`.
- `--key`: Only changes to the record with this name; a project, repository or work source, by its id or slug; an
  urgency by its id.
- `--all`: Print every change rather than the newest page.
- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/config/changes`. Success: 200 · object with `changes`, `next_before`, `total`.

**Result:** Emit `{"changes":[...]}` for JSON. With `--all`, follow each `next_before` as `before` until exhausted.

### `winter hub urgency create`

Create the urgency SLUG, at the least urgent end unless --after or --first places it. SLUG is the urgency's immutable
handle; a slug a retired urgency holds is taken.

```text
winter hub urgency create SLUG [--name NAME] [--color COLOR] [--emoji EMOJI] [--icon FILE] [--after SLUG] \
  [--first] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The urgency's display name; defaults to the slug.
- `--color`: A palette color or #rrggbb; defaults to the palette color least used.
- `--emoji`: The urgency's mark: one emoji.
- `--icon`: The urgency's mark: a small .png or .webp file.
- `--after`: Place it just after this urgency.
- `--first`: Place it first, the most urgent.

**HTTP:** `POST /api/urgencies`. Success: 201 · object with `color`, `created_at`, `created_by`, `default`, `emoji`,
`icon`, `name`, `open_chunks`, `place`, `retire_refusal`, `retired`, `revision`, `slug`, `urgency_id`.

### `winter hub urgency edit`

Change SLUG's stated fields in place; its slug never changes. Editing to what it already holds writes nothing.

```text
winter hub urgency edit SLUG [--name NAME] [--color COLOR] [--emoji EMOJI] [--icon FILE] [--clear-mark] \
  [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The urgency's display name.
- `--color`: A palette color or #rrggbb.
- `--emoji`: Mark it with one emoji, replacing any icon.
- `--icon`: Mark it with a .png or .webp file, replacing any emoji.
- `--clear-mark`: Clear its emoji or icon.

**HTTP:** `PATCH /api/urgencies/{key}`. Success: 200 · object with `color`, `created_at`, `created_by`, `default`,
`emoji`, `icon`, `name`, `open_chunks`, `place`, `retire_refusal`, `retired`, `revision`, `slug`, `urgency_id`.

### `winter hub urgency enable`

Bring a retired SLUG back at its standing place in the order; no chunk moves back to it.

```text
winter hub urgency enable SLUG [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/urgencies/{key}/enable`. Success: 200 · object with `color`, `created_at`, `created_by`, `default`,
`emoji`, `icon`, `name`, `open_chunks`, `place`, `retire_refusal`, `retired`, `revision`, `slug`, `urgency_id`.

### `winter hub urgency get`

Show SLUG's fields, its place in the order, and how many open chunks carry it.

```text
winter hub urgency get SLUG [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/urgencies/{key}`. Success: 200 · object with `color`, `created_at`, `created_by`, `default`,
`emoji`, `icon`, `name`, `open_chunks`, `place`, `retire_refusal`, `retired`, `revision`, `slug`, `urgency_id`.

### `winter hub urgency list`

List the urgencies in order, most urgent first, the default marked, each with its open-chunk count.

```text
winter hub urgency list [--include-retired] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--include-retired`: Include retired urgencies.

**HTTP:** `GET /api/urgencies`. Success: 200 · object with `urgencies`.

### `winter hub urgency order`

Set the whole live order, most urgent first: URGENCIES names every live urgency once. Setting the order that already
stands writes nothing.

```text
winter hub urgency order URGENCY... [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `URGENCY`: One or more, in order.

**HTTP:** `PUT /api/urgencies/order`. Success: 200 · object with `urgencies`.

### `winter hub urgency position`

Move the live urgency SLUG just after another (--after) or to the front (--first).

```text
winter hub urgency position SLUG [--after SLUG] [--first] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--after`: Move it just after this urgency.
- `--first`: Move it first, the most urgent.

**HTTP:** `POST /api/urgencies/order/position`. Success: 200 · object with `urgencies`.

### `winter hub urgency retire`

Retire SLUG, moving the open chunks it carries to --move-to; finished chunks keep it. Refused for the tenant's default.
Without --move-to, on an urgency open chunks carry, prints how many and the command to run. Moving open chunks needs
chunk:control beside config:edit.

```text
winter hub urgency retire SLUG [--move-to SLUG] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--move-to`: The live urgency SLUG's open chunks move to.

**HTTP:** `POST /api/urgencies/{key}/retire`. Success: 200 · object including `urgency_id`, `name`, `revision`, `slug`,
`color`, `created_at`, `created_by`, `default`, `emoji`.

## Flows

| Operation                      | Wire contract                                                                                                                                                                                                             |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tenant settings changes        | `record_kind=tenant_settings`; no query limit. All history commands discard page metadata after reading.                                                                                                                  |
| Admin set / unset              | `{"set":{"KEY":VALUE},"unset":[]}` or `{"set":{},"unset":["KEY"]}`. Return the whole resulting view. Invalid TOML, dates, times and nonfinite numbers exit 1 before GET.                                                  |
| Admin apply                    | Decode by extension, reject non-JSON data and malformed documents locally, then POST the decoded JSON object. Admin export receives JSON and emits TOML unless `--json`.                                                  |
| Config apply                   | Send the original file bytes as `application/yaml` (`.yaml` or `.yml`), `application/json` or `application/toml`. Print returned warnings separately on stderr. Preserve validation path, line and column when available. |
| Both apply commands            | Require an existing file. Unknown extensions exit 2. Send query `dry_run=true` only for preview.                                                                                                                          |
| Config export                  | GET with `version` even for the default. Decode JSON before serialization.                                                                                                                                                |
| Urgency create                 | Send `slug`, supplied `name`, `color`, mark and `after`. `--first` sets `after` to null; omit it when neither flag is given.                                                                                              |
| Urgency edit                   | Sparse fields; setting a mark nulls the other mark. Clearing sets both `emoji` and `icon` to null.                                                                                                                        |
| Urgency order / position       | `{"urgencies":[...]}` or `{"urgency":"SLUG","after":...}` with null for first.                                                                                                                                            |
| Urgency list / enable / retire | Send `retired=true` only for inclusive listing. Enable and retire are bodyless unless retirement supplies `move_to`. On blocked retirement report `open_chunks` and the replacement option.                               |

For icons select `image/png` or `image/webp` by case-insensitive extension; reject other extensions with exit 2. Send
`icon` as `{"media_type":"TYPE","data":"BASE64"}` using standard base64 of file bytes.

For urgency creation, `--first` and `--after` are mutually exclusive. Position changes require exactly one of the two.
Choose at most one mark: `--emoji`, `--icon`, or `--clear-mark` where available. Reject an empty edit.

Tenant `settings` controls `default_urgency`. Hub `admin settings` uses typed TOML values. `config apply` accepts a
complete YAML, JSON or TOML document. Submit it once, passing dry-run intent to the server. A validation failure reports
the record and path without applying the remainder. Use `record_kind` and `record_key` for history filters.
