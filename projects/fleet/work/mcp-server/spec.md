# Outside agents through MCP spec

For `epic:mcp-server`. `Principal`, `Reach`, `Access`, and `Act` are
[`epic:access-model`'s](../access-model/spec/reach.md). Paths are relative to the Winter Fleet repository.

## System

```mermaid
flowchart LR
    assistant["Assistant's servers<br/>Grok, Claude, ChatGPT"] -->|"discovery, token, /mcp"| public
    browser["Person's browser"] -->|"authorize, approval page"| board["Hub, board listener"]
    subgraph hub["Hub process"]
        public["Public listener, optional"] --> mcp["MCP and OAuth routes"]
        board --> mcp
        mcp --> access["Access: the one check"] --> services["The services the board's routes call"]
    end
```

The hub serves MCP itself (`decision:mcp-server/served-by-the-hub`) and is its own authorization server.

| Dependency            | Relied on for                                                                                                                                                                                 |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| MCP                   | Revision [2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28), and the older revisions the SDK serves on the same endpoint, since some clients still open with `initialize` |
| `mcp` Python SDK 2.4+ | Streamable HTTP in its stateless, plain-JSON mode, revision negotiation, and bearer challenges. Not its authorization server, which has no client metadata documents and no approval page     |
| Assistants            | A public HTTPS address; Claude requires port 443, and waits 10 s for a token and 30 s for a renewal                                                                                           |
| Tailscale Funnel      | One way to publish a hub on a tailnet: HTTPS on 443, 8443, or 10000 under a `*.ts.net` name                                                                                                   |

```toml
[mcp]
enabled = true                           # default: false
public_url = "https://mcp.example.com"   # an https origin with no path; default, without `listen`: the hub's public_url
listen = "127.0.0.1:8422"                # optional second listener, serving only the routes marked public below
```

With `listen` unset every route is served beside the board. With it set, `/mcp` and the OAuth routes are the only part
of the hub anyone outside can reach, and an operator funnels or proxies that port alone
(`decision:mcp-server/public-listener`). A person gives the assistant `{public_url}/mcp`, which the board's connections
page shows for copying.

The hub refuses to start with `enabled`, whether sign-in is on or off, when:

- either address is missing. Without `listen`, each defaults to the other; with it, both must be set, since the approval
  page is at the hub's own;
- either is not `https`, or this one has a path;
- `listen` names the board listener's port.

Off, by `enabled` or by the flag `mcp-server` (`decision:mcp-server/rollout-flag`), nothing can connect or call:

| State                              | `/mcp`, discovery, `/oauth/…`, connection requests                                          | Connections, listed or ended                      |
| ---------------------------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| The flag is off                    | `404` with `FlagOff`; the `[mcp]` keys read as absent                                       | The same                                          |
| `enabled = false`                  | `404 mcp-disabled`. Live connections are kept, and work again once it is true               | As usual, so one can be ended while the rest wait |
| `enabled = true`, with sign-in off | `/mcp` answers 401, `/oauth/authorize` its page; connection requests `409 sign-in-disabled` | `409 sign-in-disabled`, which the board shows     |

Both listeners are sockets of one server over one app, so its lifespan, and the sweeps in it, run once. That lifespan
enters the SDK's `session_manager.run()`. The app's outermost middleware answers 404 to any route not marked public when
the port in the request's `scope["server"]` is the second listener's; the host there is the address the connection
arrived at, which a wildcard `listen` does not name. The SDK's host and origin checks allow the host and origin of
`public_url` alone.

A caller's address is the one the login throttle uses. The server already believes `X-Forwarded-For` from a proxy on
`127.0.0.1`; one at any other address has to be in `trusted_proxies`, or every caller shares its address and one
throttle.

## Domain

```python
# src/winter_fleet/hub/domain/connections/
@dataclass(frozen=True)
class Connection:
    connection_id: str                # con_<ulid>
    tenant_id: TenantId               # exactly one
    user_id: UserId                   # who approved it
    client: OAuthClient
    acts_as: AsSelf | AsIdentity
    created_at: datetime
    last_used_at: datetime | None     # written at most once a minute; never read to end anything
    ended: Ended | None               # cause "ended" | "member-removed" | "token-reused"; by whom; when

def reach_of(c, person: Reach, identity: Reach | None) -> Reach:
    # AsSelf: person. AsIdentity: person.meet(identity). Read on every call

@dataclass(frozen=True)
class OAuthClient:
    client_id: str                    # an https URL, or "dcr_<ulid>"
    kind: Literal["metadata-document", "registered"]
    name: str
    redirect_uris: tuple[str, ...]
```

| Token         | Form                    | Life                                                                 |
| ------------- | ----------------------- | -------------------------------------------------------------------- |
| Code          | 32 random bytes         | 60 s, used once. A second use ends the connection the first one made |
| Access token  | `bza_`, as a key's form | 1 hour                                                               |
| Refresh token | `bzr_`, as a key's form | Until it is replaced or the connection ends; disuse never ends it    |

Every one is stored as a hash and names one connection. They are opaque to the client and resolved in this hub's own
store, so no other hub accepts them (`engineering:connection-token-bound`).

## Interfaces

### Routes

| Method and path                                                                       | Public | Purpose                                            |
| ------------------------------------------------------------------------------------- | :----: | -------------------------------------------------- |
| `POST /mcp`                                                                           |   ✓    | Every MCP request. `GET` and `DELETE`: 405         |
| `GET /.well-known/oauth-protected-resource`, and the same with `/mcp` appended        |   ✓    | RFC 9728                                           |
| `GET /.well-known/oauth-authorization-server`                                         |   ✓    | RFC 8414                                           |
| `POST /oauth/token`                                                                   |   ✓    | Code exchange and renewal                          |
| `POST /oauth/register`                                                                |   ✓    | RFC 7591                                           |
| `GET /oauth/authorize`                                                                |        | Starts an approval; opened in the person's browser |
| `GET /connect/{request_id}`                                                           |        | The approval page, on the board                    |
| `GET`, `POST /api/connection-requests/{request_id}…`                                  |        | What that page reads and sends                     |
| `GET /api/connections`, `GET /api/tenant/connections`, `DELETE /api/connections/{id}` |        | Oversight                                          |

### Discovery

```jsonc
// GET {public_url}/.well-known/oauth-protected-resource/mcp
{
  "resource": "{public_url}/mcp",
  "authorization_servers": ["{public_url}"],
  "scopes_supported": ["winter-fleet"],
  "bearer_methods_supported": ["header"],
  "resource_name": "Winter Fleet"
}
// GET {public_url}/.well-known/oauth-authorization-server
{
  "issuer": "{public_url}",
  "authorization_endpoint": "{the hub's public_url}/oauth/authorize", // a browser opens it, so it may stay on the tailnet
  "token_endpoint": "{public_url}/oauth/token",
  "registration_endpoint": "{public_url}/oauth/register",
  "response_types_supported": ["code"],
  "grant_types_supported": ["authorization_code", "refresh_token"],
  "code_challenge_methods_supported": ["S256"],
  "token_endpoint_auth_methods_supported": ["none"], // Claude reads metadata documents only when "none" is listed
  "client_id_metadata_document_supported": true,
  "authorization_response_iss_parameter_supported": true,
  "scopes_supported": ["winter-fleet", "offline_access"]
}
```

```http
401   WWW-Authenticate: Bearer resource_metadata="{public_url}/.well-known/oauth-protected-resource/mcp", scope="winter-fleet"
      no token, an unknown or expired one, or an ended connection (with error="invalid_token")
403   Origin present and not the public URL's own
```

`winter-fleet` is the one scope and limits nothing: the approval page decides reach. Any other scope an app asks for is
ignored, never a fault, since some ask for scopes no document lists; the token answer names the one granted.

### Registering an app

Both ways are offered (`decision:mcp-server/client-registration`), and neither asks anyone to admit the app.

```python
async def client_of(client_id: str) -> OAuthClient:
    # https URL with a path, no fragment, credentials, or dot segments -> a client ID metadata document:
    #   resolve the host once; refuse if any address is not global unicast; connect to the address checked
    #   GET, 5 s in all, no redirects, 200 only, application/json, at most 5 KiB
    #   client_id equals the URL exactly; client_name and redirect_uris present
    #   "none" is among its auth methods, in token_endpoint_auth_method or token_endpoint_auth_methods_supported. A
    #   document that gives neither field counts as "none": MCP does not require one, and a shared secret is forbidden
    #   cached by its own headers, held between 5 minutes and 24 hours. Failures are not cached; if a re-fetch fails,
    #   the last good copy serves for at most 24 hours more
    # "dcr_…" -> the stored registration
    # anything else, or any failure -> a page saying the app could not be verified. Never a redirect
```

```http
POST /oauth/register   {"client_name": "Grok", "redirect_uris": […], "token_endpoint_auth_method": "none", …}
201 {"client_id": "dcr_…", "client_name": "Grok", "redirect_uris": […], "token_endpoint_auth_method": "none"}
400 invalid_redirect_uri | invalid_client_metadata
429                          10 per client address, refilling one every 6 s
```

A redirect URI is `https`, or `http` on a loopback host, where the port may differ. Others in a registration are dropped
from what is stored, and it is refused only if none is left. A registration that has never had a connection is deleted
24 hours after it was made, when the next one arrives.

### Approving

```text
GET /oauth/authorize ? response_type=code & client_id & redirect_uri & code_challenge & code_challenge_method=S256
                     & resource & scope & state
1. auth.mode = "none": a page saying that connecting an assistant needs sign-in.
2. No session: the hub's own sign-in, and back here.
3. client_of(client_id), at most 10 fetches per person in 10 minutes; redirect_uri is one of the client's, compared
   exactly but for a loopback host's port. Otherwise: a page, never a redirect.
4. Any other fault: a page that names it, with a link back to the app's site carrying error, state, and iss. Never an
   automatic redirect, since anyone can register an app. resource is {public_url}/mcp or absent, as from a client older than the parameter; any
   other is invalid_target.
5. Write a connection request bound to this session, 10 minutes; go to /connect/{request_id}.
```

```python
# GET /api/connection-requests/{id}: a session only; one it is not bound to gets 404
class ConnectionRequestView(WireModel):
    client_name: str
    client_host: str | None             # the metadata document's host; null for a registered app, shown as unverified
    redirect_host: str                  # "the site its access will be sent to"
    redirect_is_loopback: bool
    tenants: list[TenantChoice]         # each: tenant, identities [{id, name, role, area, verbs}],
                                        # new_identity [{role, areas}]: what identity_refusal allows; own reach

# POST /api/connection-requests/{id}/approval
{"tenant_id": "ten_…", "acts_as": {"kind": "identity", "identity_id": "aid_…"}
                              | {"kind": "new-identity", "name": "grok-bot", "role_id": "rol_…", "area": AreaRef}
                              | {"kind": "self"}}
200 {"redirect_to": "{redirect_uri}?code=…&state=…&iss={public_url}"}
# POST /api/connection-requests/{id}/denial  -> the same with error=access_denied
# A request is decided once, under its row's lock: 409 already-decided after that
```

`identities` holds only what `may_act_as` allows. `new-identity` passes `identity_refusal`, and is created in the
approval's transaction. A session is the only `via` any of these accept (`product:people-approve-connections`); a key, a
connection, or an agent gets `403 people-only`, as `epic:access-keys` answers it. Both `POST`s require the hub's own
`Origin`, and the page is served with `frame-ancestors 'none'`. Identities are listed first and "as myself" last,
nothing is selected, and the role and area show beside the choice before the button is enabled.

### Tokens

```http
POST /oauth/token
grant_type=authorization_code & code & redirect_uri & code_verifier & client_id & resource
grant_type=refresh_token      & refresh_token & client_id & resource
200 {"access_token": "bza_…", "token_type": "Bearer", "expires_in": 3600, "refresh_token": "bzr_…", "scope": "winter-fleet"}
     every answer carries Cache-Control: no-store
400 {"error": "invalid_grant" | "invalid_request" | "invalid_client" | "invalid_target" | "unsupported_grant_type"}
```

```python
def renew(presented: RefreshToken) -> Pair | InvalidGrant:    # engineering:connection-token-renewal
    # One unit, under the connection's lock.
    # connection ended, or a client_id not its own -> InvalidGrant
    # never replaced                               -> a new pair; the presented token is replaced
    # first replaced at most 60 s ago              -> a lost reply, or two of the assistant's servers renewing at once:
    #                                                 another pair. The pairs already issued stay good
    # replaced longer ago                          -> end the connection, cause token-reused; InvalidGrant
```

```python
def exchange(code) -> Pair | InvalidGrant:
    # Before anything is written: the code exists and has not expired; client_id and redirect_uri are the request's;
    # code_verifier matches its challenge; resource, when given, is {public_url}/mcp. A mismatch: InvalidGrant, the code
    # still unspent.
    # A code already spent, presented with all of those right: end the connection it made; InvalidGrant.
    # Then one unit, under the identity lock: spend the code; judge the approval again as the approver and the identity stand
    # now (a member of the tenant, may_act_as); create the connection and its first pair. A refusal: InvalidGrant.
```

`remove_member` also deletes the person's connection requests for that tenant, so an approval made before a removal is
worth nothing after a return.

### Tools

```python
@dataclass(frozen=True)
class Tool:
    name: str
    verb: Permission          # offered when the reach holds it anywhere; the call's own gate then names the area
    at: Locator               # as a route's gate names its area: of_chunk, of_question, in_body, anywhere
    reads_only: bool          # MCP's readOnlyHint. A tool that changes something also sends destructiveHint: true for
                              # stop_chunk and restart_chunk, false for the rest, since a client reads its absence as true
    run: Callable[[Principal, Input], Output]
```

| Tool                                                                           | Verb              | Input → output                                                                                                                                                                                                                                             |
| ------------------------------------------------------------------------------ | ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `fleet_summary`                                                                | `fleet:view`      | `since?` (default 12 h, at most 7 days), `project?` → projects seen; counts by status; chunks landed or stopped since then; and every chunk now escalated, waiting on a person, or held, whatever its age. Each with its title, its reason, and since when |
| `list_chunks`                                                                  | `fleet:view`      | `project?`, `cursor?` → chunks, newest first, each with its status                                                                                                                                                                                         |
| `get_chunk`                                                                    | `fleet:view`      | `chunk` → where it is, its path so far, escalation and its reason, pause, what it waits on, questions, gate, last acts                                                                                                                                     |
| `list_queue`                                                                   | `fleet:view`      | `list`: `queue` or `backlog`, `project?`, `cursor?` → chunks in order                                                                                                                                                                                      |
| `list_questions`                                                               | `fleet:view`      | `project?`, `cursor?` → open questions, with their options. A chunk's answered ones are in `get_chunk`                                                                                                                                                     |
| `answer_question`                                                              | `question:answer` | `question`, `answer`                                                                                                                                                                                                                                       |
| `ingest_chunk`                                                                 | `chunk:ingest`    | `work_refs`, or `title` and `body` for a hub work item; `project?`, `urgency?`. Always the default graph                                                                                                                                                   |
| `promote_chunk`, `pause_chunk`, `resume_chunk`, `stop_chunk`, `complete_chunk` | `chunk:control`   | `chunk`                                                                                                                                                                                                                                                    |
| `requeue_chunk`                                                                | `chunk:control`   | `chunk`, `note?`                                                                                                                                                                                                                                           |
| `restart_chunk`                                                                | `chunk:control`   | `chunk`, `step?` (default: the step it stopped on), `note?`                                                                                                                                                                                                |
| `place_chunk`                                                                  | `queue:reorder`   | `chunk`, `place`: `first`, `last`, or `{before}` or `{after}` a chunk. `last` is a new `back` form of `PlacementRequest`, read under the list's lock                                                                                                       |

```text
server/discover   answered by the SDK, under the same token as every call
tools/list   the tools above whose verb the reach holds, in this order, cacheScope "private", ttlMs 60000
tools/call   token → connection → Principal → gate(tool.verb, at=tool.at), with stores narrowed per call as a route's are
             (engineering:connection-one-check). A tool not offered is judged like any other call, and refused by the gate.
             The gate census counts tools as routes, and exempts /mcp itself by name
run          one function per act, taken out of today's board route and called by both: resolve, act, publish the live
             event, turn a domain refusal into its problem
results      structuredContent under a declared outputSchema, and the same as text: at most 32 KiB each. A list with a
             cursor stops there; fleet_summary and get_chunk give the newest entries of each list and how many more
refusals     isError true, with the problem's own detail: "needs chunk:control in winter"
```

A chunk is named by its id and its answer says which project it is in. `ingest_chunk` always queues a builder and takes
no `run_as`.

```python
Principal(user_id, via=Connection(connection_id, client_name), identity, reach_of(…), hub_permissions=frozenset())
```

A connection's token is accepted at `/mcp` alone; every other route answers it 401. Under `auth.mode = "none"` `/mcp`
answers every call 401, a live connection's included, and never acts as the operator. `RedactingExporter` and the log
processors replace `bza_` and `bzr_` tokens as they do a key's.

### Oversight

| Method and path                | Who                                         | Answer                                                                                         |
| ------------------------------ | ------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `GET /api/connections`         | `member()`: the person's own in this tenant | `[ConnectionView {id, client_name, tenant, acts_as, person, created_at, last_used_at, ended}]` |
| `GET /api/tenant/connections`  | `user:manage`, tenant                       | Everyone's                                                                                     |
| `DELETE /api/connections/{id}` | `member(else_=gate(user:manage))`           | 204; its tokens are refused from the next call. Anyone else gets 404                           |

They show on the board beside keys, in account settings and in the tenant's, and in the CLI as
`winter hub connection list [--all]` and `winter hub connection end ID`, which the Python client does not gain
(`decision:access-model/new-commands`). An identity a live connection acts as is in use.

## Flows

```mermaid
sequenceDiagram
    participant P as Person's browser
    participant A as Assistant
    participant H as Hub
    P->>A: add {public_url}/mcp
    A->>H: POST /mcp
    H-->>A: 401, resource_metadata
    A->>H: both metadata documents
    A->>P: open /oauth/authorize
    P->>H: authorize, signing in if needed
    H->>H: fetch the app's metadata document, or read its registration
    H-->>P: approval page
    P->>H: approve: tenant, identity
    H-->>P: to the app's site, with the code
    A->>H: /oauth/token, code and verifier
    H->>H: one unit: spend the code, create the connection and its first pair
    H-->>A: access and refresh tokens
    A->>H: tools/list, tools/call
```

Ending a membership ends the person's connections in that tenant in the same transaction, and a return revives none
(`product:standing-connection`).

### Tracing

```text
engineering:tool-call-spans
span      "mcp tool call", a root in scope blizzard.hub.platform, linked to the request's own span. Incoming trace
          context is dropped: from headers by TraceGatedFastAPI, and from a message's _meta by removing the
          OpenTelemetry middleware the SDK installs
sampling  the root sampler keeps a span of this name and passes every other to the sampler configured today. Where
          OTEL_TRACES_SAMPLER is set, the hub builds the sampler it names and wraps that, rather than leaving it to the SDK
attributes  blizzard.mcp.tool, blizzard.connection.id, blizzard.outcome: ok | refused | error, and access-model's caller
          attributes with blizzard.caller = "connection". Never an argument, a result, or the message of an error
names     the attributes and the scope take the prefix the trace dictionary uses when they land
            (epic:winter-rebrand/trace-names)
```

## Data

| Table                 | Columns                                                                                                                                                                                                                                        | Scope                                                                                                                                                                                                                          |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `connections`         | The fields of `Connection`, with `client_id` and the client's name and host as they were at approval                                                                                                                                           | The tenant's, `reach: tenant`; `(tenant_id, user_id)`, `(tenant_id, identity_id)`                                                                                                                                              |
| `connection_tokens`   | `token_hash` unique, `connection_id`, `kind` `access` or `refresh`, `pair_id`, `issued_at`, `expires_at` null, `used_at` null, `replaced_at` null, `replaced_by` null, `ended_at` null                                                         | The tenant's; resolved through `HubScopedReads`. Access tokens go 30 days after they expire, when the connection next renews. Refresh tokens stay until the connection ends, so a replaced one is known whenever it comes back |
| `oauth_clients`       | `client_id`, `kind`, `document` JSON, `created_at`, `fetched_at` null, `fresh_until` null                                                                                                                                                      | Global                                                                                                                                                                                                                         |
| `connection_requests` | `request_id`, `session_hash`, `client_id`, `redirect_uri`, `state`, `code_challenge`, `expires_at`, `code_hash` null, `code_expires_at` null, `user_id`, `tenant_id` null, `approval` JSON null (the `acts_as` approved), `connection_id` null | Global: no tenant is chosen yet. Rows a day past expiry go when a new one is written                                                                                                                                           |

An act has `via: "connection"`, the connection's id, and the app's name (`product:connection-acts`). `GET /api/events`
gains `actor=connection:con_…`.

## Open questions

- **Engineering:** Which registration, callback, and protocol revision the Grok consumer app uses, which its
  documentation does not say. One public account of connecting Grok Bot, not from its maker, says it registers
  dynamically and returns to `https://www.cursor.com/agents/mcp/oauth/callback`, so `POST /oauth/register` stays, and
  the approval page would name `www.cursor.com` as the site. Connecting it to a test hub settles it.
