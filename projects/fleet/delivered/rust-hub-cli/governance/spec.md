# Administer tenants and membership

## Interfaces

`product:governance-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved bearer
for that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`. With no
selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body unless a
command specifies a projection or document format. Warnings go to stderr.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub member list --tenant "$TENANT" --json
```

### `winter hub tenant create`

Create a tenant named NAME — its packaged graphs minted — usable the moment this answers. A name is a label: it is never
refused for being taken, so the printed tenant id is what later verbs name it by.

```text
winter hub tenant create NAME [--admin USER_ID] [--json] [--hub-url URL]
```

- `--admin`: Grant this user the admin role in it.

**HTTP:** `POST /api/admin/tenants`. Success: 201 · object with `closed_at`, `created_at`, `created_by`, `name`,
`state`, `tenant_id`.

### `winter hub tenant delete`

Delete TENANT_ID and every row it holds; it cannot be undone. The hub closes the tenant at once, so its people and
runners lose it, and removes its rows: a small tenant within this call, a large one in the background — watch it with
'tenant list'. Asking again while a deletion is underway changes nothing. The hub's only open tenant is refused.

```text
winter hub tenant delete TENANT_ID [--yes] [--json] [--hub-url URL]
```

- `--yes`: Skip the confirmation prompt.

**HTTP:** `DELETE /api/admin/tenants/{tenant_id}`. Success: 200 or 202 · object with `rows_removed`, `state`,
`tenant_id`.

**Result:** Confirm unless `--yes`. HTTP 202 closes access immediately but deletion is still running. HTTP 200 reports
rows removed. Treat 410 as already deleted with `rows_removed: null`.

### `winter hub tenant list`

Every tenant the hub holds, oldest first: open ones, and those whose deletion is underway with when it began.

```text
winter hub tenant list [--json] [--hub-url URL]
```

**HTTP:** `GET /api/admin/tenants`. Success: 200 · array of records with `closed_at`, `created_at`, `created_by`,
`name`, `state`, `tenant_id`.

### `winter hub tenant rename`

Rename the open tenant TENANT_ID to NAME; its id does not change.

```text
winter hub tenant rename TENANT_ID NAME [--json] [--hub-url URL]
```

**HTTP:** `PATCH /api/admin/tenants/{tenant_id}`. Success: 200 · object with `closed_at`, `created_at`, `created_by`,
`name`, `state`, `tenant_id`.

### `winter hub member grant`

Give the member USER_ID the role ROLE in the tenant, or change the one they hold. USER_ID is a user id, never a username
or an email; one who is not yet a member needs an invitation — a hub administrator may grant them directly. Nobody
changes their own role, and the tenant's last admin keeps theirs.

```text
winter hub member grant USER_ID ROLE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `ROLE`: Choose one of `guest`, `contributor`, `admin`.

**HTTP:** `PUT /api/members/{user_id}`. Success: 200 · object with `assignable_roles`, `created_at`, `display_name`,
`email`, `hub_admin`, `identities`, `revocable`, `role`, `user_id`, `username`.

### `winter hub member list`

Every member of the tenant: user id, username, role, email, and whether they are also a hub administrator.

```text
winter hub member list [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/members`. Success: 200 · array of records with `assignable_roles`, `created_at`, `display_name`,
`email`, `hub_admin`, `identities`, `revocable`, `role`, `user_id`, `username`.

### `winter hub member revoke`

Revoke USER_ID's membership in the tenant. Nobody revokes their own, and the tenant's last admin keeps theirs.

```text
winter hub member revoke USER_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `DELETE /api/members/{user_id}`. Success: 204.

**Result:** After success, `--json` emits `{"user_id":"ID","revoked":true}`.

### `winter hub invite create`

Invite --email into the tenant as --role and print the invitation's link. The link is shown this once — the hub keeps
only its hash, so it cannot be printed again — and the hub sends no mail: hand it to the person yourself.

```text
winter hub invite create --email EMAIL --role VALUE [--expires DAYS] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--email`: The one address that may accept the invitation.
- `--role`: The role it admits as. Choose one of `guest`, `contributor`, `admin`.
- `--expires`: Whole days the invitation stays live. Integer, `1<=N<=30`. Default: `7`.

**HTTP:** `POST /api/invitations`. Success: 201 · object with `invitation`, `token`.

### `winter hub invite list`

Every invitation of the tenant, oldest first: email, role, state (live, accepted by whom, expired, revoked), who issued
it — never its link.

```text
winter hub invite list [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/invitations`. Success: 200 · object with `invitations`.

### `winter hub invite revoke`

Revoke INVITATION_ID, live or expired, so its link admits nobody; an accepted one stays accepted.

```text
winter hub invite revoke INVITATION_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/invitations/{invitation_id}/revocations`. Success: 201 · object with `accepted_by`, `created_at`,
`created_by`, `email`, `expires_at`, `invitation_id`, `role`, `state`.

### `winter hub admin grant`

Make USER_ID a hub administrator; it grants nothing inside any tenant by itself.

```text
winter hub admin grant USER_ID [--json] [--hub-url URL]
```

**HTTP:** `PUT /api/admin/hub-admins/{user_id}`. Success: 200 · object with `display_name`, `email`, `user_id`,
`username`.

### `winter hub admin list`

Every hub administrator: user id, username, email.

```text
winter hub admin list [--json] [--hub-url URL]
```

**HTTP:** `GET /api/admin/hub-admins`. Success: 200 · array of records with `display_name`, `email`, `user_id`,
`username`.

### `winter hub admin revoke`

Revoke USER_ID's hub administrator role; the hub's last one keeps theirs.

```text
winter hub admin revoke USER_ID [--json] [--hub-url URL]
```

**HTTP:** `DELETE /api/admin/hub-admins/{user_id}`. Success: 204.

**Result:** After success, `--json` emits `{"user_id":"ID","revoked":true}`.

## Flows

- Tenant create sends `name` and `admin_user_id` (null without `--admin`); rename sends only `name`. DELETE is bodyless.
  On 410 synthesize `{"tenant_id":"ID","state":"deleted","rows_removed":null}` and exit 0.
- Member grant sends `{"role":"ROLE"}`. Admin grant and both revocations are bodyless.
- Invitation creation sends `email`, `role` and integer `expires_in` in days. Text includes the invitation ID,
  expiration and `{hub_url}/invite/{token}` once. Revoke sends `{}`.
