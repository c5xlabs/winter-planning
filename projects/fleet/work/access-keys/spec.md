# Access keys spec

For `epic:access-keys`. `Principal`, `Reach`, `Access`, and `Act` are
[`epic:access-model`'s](../access-model/spec/reach.md). Paths are relative to the Winter Fleet repository.

## System

```mermaid
flowchart LR
    person["Signed-in person<br/>board or CLI"] -->|create, approve a code| hub
    machine["Machine with no browser"] -->|"device grant, RFC 8628"| hub
    machine -->|"Authorization: Bearer bzk_…"| hub
    hub["Hub"] --> check["Access: the one check"]
```

| Limit                                   | Value                                                             |
| --------------------------------------- | ----------------------------------------------------------------- |
| Lifetime asked for                      | 1 to 365 days, or the tenant's `max_key_lifetime_days` when lower |
| Lifetime when none is asked for         | 90 days, or the tenant's limit when lower                         |
| Shown as expiring soon                  | 14 days before expiry                                             |
| `last_used_at` written                  | At most once a minute per key                                     |
| A code's life, and its polling interval | 600 s; 5 s, plus 5 s after each `slow_down`                       |
| Failed code entries                     | 10 per person and 30 per client address in 10 minutes, then `429` |
| Device requests                         | 10 per client address, refilling one every 6 s (`IpThrottle`)     |

## Domain

```python
# src/winter_fleet/hub/auth/keys.py
@dataclass(frozen=True)
class KeyToken:
    # engineering:key-recognizable, decision:access-keys/token-prefix. "bzk_" + 43 base62 characters of 32 random bytes + 6 base62 characters of their CRC32.
    # The documented pattern for scanners: \bbzk_[0-9A-Za-z]{49}\b
    plaintext: str
    hash: str                         # sha256 hex: all the hub stores (engineering:key-hashed-at-rest)

type ActsAs = AsPerson | AsIdentity   # AsPerson(role_id, area) | AsIdentity(identity_id)

@dataclass(frozen=True)
class AccessKey:
    key_id: str                       # key_<ulid>
    user_id: UserId                   # its person
    name: str                         # 1 to 64 characters; unique among the person's live keys in the tenant, but for one it replaces
    hint: str                         # the token's last four characters
    acts_as: ActsAs
    created_at: datetime
    expires_at: datetime
    ended: Ended | None               # cause "revoked" | "member-removed"; by whom; when

def reach_of(key: AccessKey, person: Reach, identity: Reach | None, role: Role | None) -> Reach:
    # decision:access-model/both-allow
    # AsPerson    person.meet(a reach holding role's verbs in area, and nothing elsewhere)
    # AsIdentity  person.meet(identity)

def creation_refusal(by: Principal, want: NewKey, limit_days: int) -> KeyRefusal | None:
    # SignInNeeded      by.via is not Session (engineering rule of product:people-create-keys; whatever by's role)
    # LifetimeTooLong   names the longest allowed
    # MayNotActAs       AsIdentity: not may_act_as(by, identity)
    # BeyondPerson      AsPerson: a verb of role that counts in area is not held by `by` there
    # NameTaken         a live key of theirs has the name, and want.replaces is not that key
```

```mermaid
stateDiagram-v2
    [*] --> Live: created
    Live --> Expired: expires_at passes
    Live --> Ended: revoked, or its person leaves the tenant
```

Nothing leaves `Expired` or `Ended`. A person who rejoins gets neither back.

## Interfaces

### Presenting a key

```text
Order in src/winter_fleet/hub/api/auth_session.py, after runner and host tokens:
  auth.mode = "none"               the operator, as today; but a bzk_ bearer is answered 409 sign-in-disabled
  the bz_session cookie            a session, as today
  Authorization: Bearer bzk_…      a key; anything else is a session id, as today

A key resolves in tenant admission, on every request, with no cache (engineering:key-checked-every-call):
  hash → key, through HubScopedReads.credentials, the tenant not being known yet
  no such key                      401 authentication-unresolved
  ended, or expires_at <= now      401 key-revoked | key-expired {name, at}
  X-Winter-Tenant names another    404 tenant-not-found, as for a tenant the caller is not in
  otherwise                        Principal(user_id, via=<the AccessKey itself>, identity, reach_of(…), hub_permissions=∅)
```

No hub-level route resolves a key but `GET /api/me`, which answers it with its own tenant and reach and names no other.
A traceparent sent with a live key is continued, as a session's is. `GET /api/auth/authorize` accepts a session alone,
so a key is never traded for its person's sign-in, at the hub or at a runner. `access-model`'s `OwnGrant` rule applies
to its person and its identity. `move_role` judges a key that holds the role by the key's own reach, in its area;
`OwnGrant` refuses it only when that key is the caller. The event stream opened with a key is registered under the key's
id. It ends when the key is revoked, and a timer ends it at `expires_at`. The key is read again after the stream is
registered and before its first frame, so a revocation in between still ends it (`engineering:key-ends-streams`).

### Managing keys

| Method and path             | Who                               | Body → answer                                                                                                       |
| --------------------------- | --------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `GET /api/keys/choices`     | `member()`                        | `{roles: [{role, areas}], identities, longest_days, default_days}`: what `creation_refusal` would allow this person |
| `POST /api/keys`            | `member()`                        | `NewKey` → 201 `{key: KeyView, value: "bzk_…"}`, the one answer that holds the value                                |
| `GET /api/keys`             | `member()`                        | `[KeyView]`: their own in this tenant, live first; expired and ended ones for 90 days                               |
| `GET /api/tenant/keys`      | `user:manage`, tenant             | `[KeyView]`: everyone's                                                                                             |
| `DELETE /api/keys/{key_id}` | `member(else_=gate(user:manage))` | 204, also when already ended. Anyone else gets 404. A key cannot end its person's keys by being theirs              |

```python
class NewKey(WireModel):
    name: str
    acts_as: {"kind": "person", "role_id": str, "area": AreaRef} | {"kind": "identity", "identity_id": str}
    expires_in_days: int | None = None
    replaces: str | None = None         # a live key of the caller's whose name this one takes. It goes on working

class KeyView(WireModel):
    key_id: str; name: str; hint: str
    person: PersonRef
    acts_as: ActsAsView              # the role and area, or the identity with its own grant
    created_at: str; expires_at: str; last_used_at: str | None
    state: Literal["live", "expiring-soon", "expired", "ended"] | Unrecognized    # open enum
```

| Refusal           | Answer                                                            |
| ----------------- | ----------------------------------------------------------------- |
| `SignInNeeded`    | `403 people-only`: the caller is a key, a connection, or an agent |
| `LifetimeTooLong` | `422 key-lifetime {longest_days}`                                 |
| `MayNotActAs`     | `403 may-not-act-as {verb, area}`, the first verb missing         |
| `BeyondPerson`    | `403 permission-required {verb, area}`                            |
| `NameTaken`       | `409 key-name-taken`                                              |
| Sign-in is off    | `409 sign-in-disabled`                                            |

Creating judges and writes in one identity unit, so it cannot pass a removal. Creating and ending a key write the acts
`key.create` and `key.revoke`, whose `verb` is null when the key is the caller's own. These services read and write in
the tenant's scope and filter by person themselves, as `access-model`'s member views do: a member granted one project
alone has keys too, and a narrowed read returns no row of a `tenant` table.

Replacing a key is creating another while the first still works. With `replaces` it keeps the name, so installing it
swaps the value in one write and whatever names the key carries on. `winter hub key revoke` takes an id where two live
keys share a name. On a hub with sign-in turned off these routes, and those below, answer `409 sign-in-disabled`, and
the board shows that message in place of the list.

### Approving by code

```http
# engineering:standard-device-grant
POST /api/auth/device/code                     application/x-www-form-urlencoded
client_id=winter-cli&machine_name=build-box        # 1 to 64 printable characters, else invalid_request
200 {"device_code": "…", "user_code": "MFHE-349A", "verification_uri": "https://hub.example.com/activate",
     "expires_in": 600, "interval": 5}

POST /api/auth/device/token
grant_type=urn:ietf:params:oauth:grant-type:device_code&device_code=…&client_id=winter-cli
400 {"error": "authorization_pending" | "slow_down" | "access_denied" | "expired_token"}
400 {"error": "invalid_grant"}                 already used, or never issued
400 {"error": "invalid_client" | "invalid_request" | "unsupported_grant_type"}
     every answer of both routes carries Cache-Control: no-store
200 {"access_token": "…", "token_type": "Bearer", "kind": "session"}
200 {"access_token": "bzk_…", "token_type": "Bearer", "kind": "key", "key": KeyView, "tenant_id": "ten_…"}
```

`verification_uri` is built on `public_url`, or on the request's own base URL when that is unset. The response leaves
out `verification_uri_complete`, so a link can never arrive with a code filled in.

```http
# The /activate page. Session cookie only; Origin must be the hub's own.
POST /api/auth/device/lookups    {"user_code": "mfhe349a"}       # case and dash ignored
200 {"request_id": "dev_…", "machine_name": "build-box", "address": "203.0.113.7", "asked_at": "…", "expires_at": "…"}
404 no-such-code                  unknown, used, denied, or expired alike; counts as a failed entry

POST /api/auth/device/requests/{request_id}/approval
{"grant": {"kind": "session"}}  |  {"grant": {"kind": "key", "tenant_id": "ten_…", "key": NewKey}}
204 | 404 | 409 already-decided | the refusals of creation_refusal

POST /api/auth/device/requests/{request_id}/denial               204, also after an approval not yet redeemed
                                                                  409 already-decided once it is used
```

The user code is eight characters of `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, 2^40 values. The page labels the name and
address as what the machine says (`engineering:machine-name-unverified`), selects neither grant, and carries the warning
that `product:approve-by-code` asks for.

### CLI

Added to `winter hub` alone (`decision:access-keys/new-commands`). The parity suite lists these commands, `--as-key`,
and the setting `max_key_lifetime_days` as the native client's own.

```text
winter hub key create NAME (--role ROLE [--project P] | --identity IDENTITY) [--expires-days N] [--replace] [--install]
winter hub key list [--all]                    # --all: every key in the tenant
winter hub key revoke KEY
winter hub key install                         # reads the value from a hidden prompt, or stdin when it is not a terminal
winter hub key uninstall [KEY]
winter hub login --code [--machine-name NAME]  # device grant; installs whichever it is given
winter hub whoami                              # who the next command acts as, why, and in which tenant

--as-key NAME, or WH_KEY=NAME                  # on every command: an installed key, by name
```

`install` calls `GET /api/keys/self` with the value before storing it, and so learns its name, tenant, and expiry. A
value on the command line is a usage error (`engineering:key-install-hidden-input`). `GET /api/keys/self` answers the
presented key's own `KeyView` and tenant, and is gated by `key_itself()`, a gate this epic adds: any live key, whatever
its role, and nothing else.

```json5
// winter/fleet/keys.json under the state home, beside sessions.json: mode 0600 in a 0700 directory, and locked and
// replaced whole as the native client does that file
{
  "https://hub.example.com": {
    "ten_01J…": { "key_id": "key_01J…", "name": "build-box", "value": "bzk_…", "expires_at": "2027-03-19T00:00:00Z" }
  }
}
```

## Flows

### Which credential a command uses

```text
engineering:session-before-key
1. Inside a session the fleet runs: that session's own credential, or none
   (engineering:agent-access/fleet-session-credential).
2. --as-key or WH_KEY: the key of that name for this hub, in the tenant --tenant or WH_TENANT names if any. None
   installed, or one in each of several tenants: exit 2, listing them. Refused: fail. Never anything else. A key's value
   given in place of its name exits 2 without being repeated.
3. A stored session: the session. On 401 authentication-required with a key installed, go to 4, once, and print
   "sign-in lapsed; using key build-box" to stderr.
4. The installed key of the tenant --tenant or WH_TENANT names. None named: the only installed key; with several,
   exit 2 and list them.
5. Nothing: today's "not authenticated".
```

`winter-fleet runner init` chooses the credential it adds a host with by the same order, with `WH_KEY` and its own
`--tenant`; it gains no `--as-key`. It reads `keys.json` and never writes it. The key needs `runner:add` at the tenant.
The host's runners are added with the host's own token, as today. `WH_KEY` is a new setting, so it has no `BZ_` name.

Installing a key while a session is stored prints that commands go on using the sign-in unless the key is named. A
command refused for an expired key prints `Error: key build-box expired on 2026-12-01`, for a revoked one
`Error: key build-box was revoked on 2026-12-01`, and for one the hub does not know
`Error: the hub does not know key build-box`. None of them says to run `winter hub login`, as other refused credentials
do.

### A code, from request to credential

```mermaid
sequenceDiagram
    participant M as Machine
    participant H as Hub
    participant P as Person's browser
    M->>H: device/code
    H-->>M: device_code, user_code
    loop every 5 s
        M->>H: device/token
        H-->>M: authorization_pending
    end
    P->>H: lookup user_code
    P->>H: approve with a key's settings
    H->>H: judge creation_refusal, store the settings
    M->>H: device/token
    H->>H: one unit: judge again as the approver stands now, create the key or session, mark the request used
    H-->>M: the value, once
```

The value is created at that last poll, so the hub never stores it in plaintext. The key's act names the approver,
`via: "session"`, since the machine that polls is nobody yet. If the reply is lost, the request is spent: the machine
starts over, and the unused key shows in its person's list. If the second judgement refuses, the poll answers
`access_denied` with an `error_description` that names the refusal, which the CLI prints.

## Data

| Table             | Columns                                                                                                                                                                                                                                           | Keys and indexes                                                                                                       |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `access_keys`     | `key_id`, `user_id`, `name`, `hint`, `token_hash`, `acts_as` `person` or `identity`, `role_id` null, `project_id` null, `identity_id` null, `created_at`, `expires_at`, `last_used_at` null, `ended_at` null, `ended_cause` null, `ended_by` null | PK `key_id`; unique `token_hash`, hub-wide; `(tenant_id, user_id)`, `(tenant_id, role_id)`, `(tenant_id, identity_id)` |
| `device_requests` | `request_id`, `device_code_hash`, `user_code_hash`, `machine_name`, `address`, `asked_at`, `expires_at`, `polled_at` null, `interval_seconds`, `state` `pending`, `approved`, `denied`, or `used`, `user_id` null, `grant` JSON null              | PK `request_id`; unique `device_code_hash`; unique `user_code_hash` while pending                                      |

The hub's revisions form one line, so the three this epic adds are not built at once. They land in this order:
`access_keys`, the column of `tenant_settings`, `device_requests`.

`access_keys` is the tenant's, `reach: tenant`. `device_requests` joins `GLOBAL_TABLES`, since a code is entered before
any tenant is chosen; rows a day past expiry are deleted when a new one is written. The tenant setting
`max_key_lifetime_days` (1 to 365, unset by default) is a column of `tenant_settings`, a field of `/api/settings`, a key
of `winter hub settings set`, and a key of a configuration file's `settings` section, all under `config:edit`. It is
checked when a key is created and changes no key that exists. A `null`, or `winter hub settings unset`, clears it.

Ending a membership revokes the person's keys, and denies the codes they approved for a key in that tenant and nobody
has redeemed, in the same transaction, as `access-model`'s `remove_member` provides.

A live key that acts as an identity counts as using it, so the identity cannot be removed. Were the identity missing all
the same, the key would reach nothing.

An act done with a key has `via: "key"`, its `key_id`, and its name at the time (`product:acts-name-the-key`). Its spans
carry `blizzard.caller = "key"` and `blizzard.access_key.id`, under the prefix the trace dictionary uses when they land,
as `access-model`'s do. `RedactingExporter` and the log processors replace anything that matches the documented pattern.
