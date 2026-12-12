# Maintain forge access without exposing secrets

## Interfaces

`product:connections-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved
bearer for that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`.
With no selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body
unless a command specifies a projection or document format. Warnings go to stderr.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub credential check "$CREDENTIAL" --tenant "$TENANT" --json
```

### `winter hub forge create`

Add forge SLUG at revision 1.

```text
winter hub forge create SLUG [--name NAME] --kind KIND --api-base API_BASE [--web-base WEB_BASE] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The forge's display name (default: SLUG).
- `--kind`: The forge kind (github).
- `--api-base`: The forge's HTTP API origin.
- `--web-base`: The forge's web origin (default: derived from its API origin).

**HTTP:** `POST /api/forges`. Success: 201 · object including `forge_id`, `name`, `revision`, `slug`, `api_base`,
`budgets`, `created_at`, `created_by`, `created_by_name`.

### `winter hub forge edit`

Change only the stated fields of FORGE; a no-op keeps its revision.

```text
winter hub forge edit FORGE [--slug SLUG] [--name NAME] [--api-base API_BASE] [--web-base WEB_BASE] \
  [--clear-web-base] [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--slug`: The new slug; the former one keeps resolving until claimed.
- `--name`: The new display name.
- `--api-base`: The new API origin.
- `--web-base`: The new web origin.
- `--clear-web-base`: Derive the web origin from the API origin.
- `--if-match`: Refuse the change unless the forge is still at this revision. Integer.

**HTTP:** `PATCH /api/forges/{forge}`. Success: 200 · object including `forge_id`, `name`, `revision`, `slug`,
`api_base`, `budgets`, `created_at`, `created_by`, `created_by_name`.

### `winter hub forge enable`

Re-enable FORGE.

```text
winter hub forge enable FORGE [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--if-match`: Refuse the change unless the forge is still at this revision. Integer.

**HTTP:** `POST /api/forges/{forge}/enable`. Success: 200 · object including `forge_id`, `name`, `revision`, `slug`,
`api_base`, `budgets`, `created_at`, `created_by`, `created_by_name`.

### `winter hub forge get`

Show FORGE by id, current slug or former slug, with the capabilities it offers, its linked records and each rate
budget's last reading.

```text
winter hub forge get FORGE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/forges/{forge}`. Success: 200 · object including `forge_id`, `name`, `revision`, `slug`, `api_base`,
`budgets`, `created_at`, `created_by`, `created_by_name`.

### `winter hub forge list`

List forges by slug with their id, revision, state and API origin.

```text
winter hub forge list [--include-retired] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--include-retired`: Also list retired forges.

**HTTP:** `GET /api/forges`. Success: 200 · object with `forges`.

**Result:** `--json` emits the ordered array of records directly, without a page wrapper.

### `winter hub forge retire`

Retire FORGE, refusing while an enabled record names it.

```text
winter hub forge retire FORGE [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--if-match`: Refuse the change unless the forge is still at this revision. Integer.

**HTTP:** `POST /api/forges/{forge}/retire`. Success: 200 · object including `forge_id`, `name`, `revision`, `slug`,
`api_base`, `budgets`, `created_at`, `created_by`, `created_by_name`.

### `winter hub credential check`

Check CREDENTIAL read-only against the repositories and work sources it acts for — those given by --repo and --source,
else every enabled one naming it — reporting each operation proven, granted, unproven, refused or unsupported. Nothing
is written to the forge or stored. Exits 1 when any operation is refused or unsupported, or when the check reached none
of its uses, else 0. Refused when a --repo or --source does not act with CREDENTIAL, or when its secret is missing or
retired.

```text
winter hub credential check CREDENTIAL [--repo REPO]... [--source SOURCE]... [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--repo`: Check only this repository, by id or slug; repeatable.
- `--source`: Check only this work source, by id or slug; repeatable.

**HTTP:** `POST /api/credentials/{credential}/checks`. Success: 200 · object with `binding`, `credential`,
`granted_permissions`, `mint`, `not_evaluated`, `unreached_reason`, `uses`, `variant`, `variant_contradicted`.

**Result:** Send supplied repository and work-source IDs as `repositories` and `work_sources` arrays. Allow 75 s. Return
the report even when its verdict requires exit 1.

### `winter hub credential create`

Add credential SLUG at revision 1 on the forge --forge names. Refused when SLUG is another credential's, when another
credential on the forge already acts as the same authority, or when the secret is missing or retired.

```text
winter hub credential create SLUG [--name NAME] --forge FORGE --binding BINDING --secret SECRET \
  [--variant VALUE] [--app-id N] [--installation-id N] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The credential's display name; its slug when omitted.
- `--forge`: The forge the credential acts on, by id or slug.
- `--binding`: How the credential authenticates: one of github.token, github.app-installation.
- `--secret`: The stored secret the credential reads.
- `--variant`: Which kind of GitHub token the secret holds; it names how a refused check read is reported. Choose one of
  `classic`, `fine-grained`.
- `--app-id`: The GitHub App's id, for a github.app-installation credential. Integer.
- `--installation-id`: The GitHub App installation's id, for a github.app-installation credential. Integer.

**HTTP:** `POST /api/credentials`. Success: 201 · object including `credential_id`, `forge_id`, `name`, `revision`,
`slug`, `authority`, `binding`, `created_at`, `created_by`.

### `winter hub credential edit`

Change only the fields given on CREDENTIAL; a no-op keeps its revision. Any setting given replaces all its settings, so
give every setting its binding requires. Refused when the new slug is another credential's, when --if-match names a
stale revision, or when the change would take away a capability an enabled repository acting with it needs.

```text
winter hub credential edit CREDENTIAL [--slug SLUG] [--name NAME] [--secret SECRET] [--variant VALUE] \
  [--app-id N] [--installation-id N] [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--slug`: The new slug; the one it leaves keeps naming the credential.
- `--name`: The new display name.
- `--secret`: The new secret; every record naming the credential follows it.
- `--variant`: Which kind of GitHub token the secret holds; it names how a refused check read is reported. Choose one of
  `classic`, `fine-grained`.
- `--app-id`: The GitHub App's id, for a github.app-installation credential. Integer.
- `--installation-id`: The GitHub App installation's id, for a github.app-installation credential. Integer.
- `--if-match`: Refuse the change unless the credential is still at this revision. Integer.

**HTTP:** `PATCH /api/credentials/{credential}`. Success: 200 · object including `credential_id`, `forge_id`, `name`,
`revision`, `slug`, `authority`, `binding`, `created_at`, `created_by`.

### `winter hub credential enable`

Re-enable a retired CREDENTIAL. Refused while its secret is retired.

```text
winter hub credential enable CREDENTIAL [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--if-match`: Refuse the change unless the credential is still at this revision. Integer.

**HTTP:** `POST /api/credentials/{credential}/enable`. Success: 200 · object including `credential_id`, `forge_id`,
`name`, `revision`, `slug`, `authority`, `binding`, `created_at`, `created_by`.

### `winter hub credential get`

Show CREDENTIAL — named by its id, its slug, or a slug it has left — with its fields and every repository and work
source naming it.

```text
winter hub credential get CREDENTIAL [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/credentials/{credential}`. Success: 200 · object including `credential_id`, `forge_id`, `name`,
`revision`, `slug`, `authority`, `binding`, `created_at`, `created_by`.

### `winter hub credential list`

List credentials by slug with their id, revision, state, forge, binding and authority.

```text
winter hub credential list [--include-retired] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--include-retired`: Also list retired credentials.

**HTTP:** `GET /api/credentials`. Success: 200 · object with `bindings`, `credentials`, `forge_bindings`.

**Result:** `--json` emits the ordered array of records directly, without a page wrapper.

### `winter hub credential retire`

Retire CREDENTIAL, refusing while an enabled record names it.

```text
winter hub credential retire CREDENTIAL [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--if-match`: Refuse the change unless the credential is still at this revision. Integer.

**HTTP:** `POST /api/credentials/{credential}/retire`. Success: 200 · object including `credential_id`, `forge_id`,
`name`, `revision`, `slug`, `authority`, `binding`, `created_at`, `created_by`.

### `winter hub secret create`

Store a new secret NAME, its value read from stdin — never an argument. Refused for a name that already exists — replace
it with `secret set`. Trailing CR/LF is stripped; an empty value is refused.

```text
winter hub secret create NAME [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/secrets`. Success: 201 · object with `created_at`, `name`, `references`, `replaced_at`,
`replaced_by`, `replaced_by_name`, `retirable`, `retired`, `revision`.

### `winter hub secret enable`

Re-enable a retired NAME.

```text
winter hub secret enable NAME [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/secrets/{name}/enable`. Success: 200 · object with `created_at`, `name`, `references`,
`replaced_at`, `replaced_by`, `replaced_by_name`, `retirable`, `retired`, `revision`.

### `winter hub secret get`

Show NAME's metadata — revision, who replaced it and when. Never its value.

```text
winter hub secret get NAME [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/secrets/{name}`. Success: 200 · object with `created_at`, `name`, `references`, `replaced_at`,
`replaced_by`, `replaced_by_name`, `retirable`, `retired`, `revision`.

### `winter hub secret list`

List secrets — name, revision, retired. Never a value.

```text
winter hub secret list [--include-retired] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--include-retired`: Also list retired secrets.

**HTTP:** `GET /api/secrets`. Success: 200 · array of records with `created_at`, `name`, `references`, `replaced_at`,
`replaced_by`, `replaced_by_name`, `retirable`, `retired`, `revision`.

### `winter hub secret retire`

Retire NAME — a reversible brake; a retired secret cannot be replaced. Refused while an active record still uses it; the
refusal names those records.

```text
winter hub secret retire NAME [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/secrets/{name}/retire`. Success: 200 · object with `created_at`, `name`, `references`,
`replaced_at`, `replaced_by`, `replaced_by_name`, `retirable`, `retired`, `revision`.

### `winter hub secret set`

Replace NAME's value, read from stdin — never an argument. Refused for a name that does not exist — create it with
`secret create`. Trailing CR/LF is stripped; an empty value is refused.

```text
winter hub secret set NAME [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `PUT /api/secrets/{name}/value`. Success: 200 · object with `created_at`, `name`, `references`, `replaced_at`,
`replaced_by`, `replaced_by_name`, `retirable`, `retired`, `revision`.

## Flows

- Forge create sends `slug`, `name`, `kind`, `api_base` and `web_base`, including null for absent optional values. Edit
  sends supplied fields, with `web_base: null` for `--clear-web-base`.
- Credential create sends `slug`, optional `name`, `forge`, `binding`, `secret` and `settings`. Nest supplied `variant`,
  `app_id` and `installation_id` under `settings`, even if the result is `{}` on create. Edit includes only supplied
  `slug`, `name`, `secret` and a nonempty settings replacement.
- Check sends `{}` without filters. Print results before exit 1 for `refused` or `unsupported` on mint or any use
  operation, or a nonempty `uses` list without any `reached` use. Empty uses alone do not imply failure.
- Lists add `include_retired=true` only on request. Enable and retire send no body.

Reject empty forge and credential edits. `--web-base` and `--clear-web-base` are mutually exclusive. Creating a secret
sends `name` and `value`; replacing one sends just `value`. An unknown secret is not created by replacement.

A forge identifies the service origin. A credential binds that forge to an authentication method and a secret name. Read
secret values only from stdin; strip trailing line endings and refuse empty values. Never substitute a create for a
failed replacement or a replacement for a failed create. A stale revision fails without retry.
