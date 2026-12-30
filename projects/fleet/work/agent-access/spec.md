# Agents that act on the hub spec

For `epic:agent-access`. `Principal`, `Reach`, `Access`, `StartCheck`, and `Act` are
[`epic:access-model`'s](../access-model/spec/reach.md). Paths are relative to the Winter Fleet repository.

## System

```mermaid
flowchart LR
    hub["Hub"] -->|"1: claim or next step, as today"| runner["Runner"]
    runner -->|"2: hub-access, under the runner's credential"| hub
    runner -->|"3: launches with WH_TOKEN"| agent["Agent-operator<br/>winter hub"]
    agent -->|"4: Bearer wfw_…"| hub
    agent -->|spans, lease token| runner
```

The agent acts through the CLI a person uses (`decision:agent-access/agent-surface`). The runner's own credential is not
changed (`engineering:runner-token-unchanged`).

## Domain

```python
# src/winter_fleet/hub/domain/agent_access/
type RunAs = Builder | AsPerson | AsIdentity      # AsIdentity(identity_id). Builder is the default everywhere

@dataclass(frozen=True)
class RunGrant:
    reach: Reach
    hub_permissions: frozenset[Permission]

def run_grant(run_as: RunAs, person: Principal) -> RunGrant:
    # What the work runs with, before anyone's loss narrows it.
    # Builder     nothing
    # AsPerson    the accountable person's reach, with their hub permissions if they are a hub administrator
    # AsIdentity  the identity's own grant in full, not its overlap with the person

def covers(by: Principal, grant: RunGrant) -> bool:
    # by.reach.includes(grant.reach) and grant.hub_permissions ⊆ by.hub_permissions

def choice_refusal(by: Principal, run_as: RunAs, answers_to: UserId) -> MayNotRunAs | None:
    # Asked when run_as is set, and again whenever an act by something that is not a session makes work answer to a
    # person: a key, connection, or agent that ingests or promotes. Refused unless covers(by, run_grant(run_as, answers_to)).
    # So an agent running as an identity cannot queue work on its person's whole behalf.
```

| Place          | Run as                                                                                                                         |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Chunk          | Its own. Set at ingest, work item creation, or a routine run; changed by an edit; every other way of creating one is `Builder` |
| Cadence        | Its own; each chunk it mints is given it at the mint                                                                           |
| Chunks grouped | The survivor's (`product:edits-held-to-reach`)                                                                                 |

### Graph nodes

```yaml
sessions:
  operate: { model: sonnet }
nodes:
  build:
    prompt: ./prompts/build.md
  set-up-cadence:
    acts_on_hub: true          # boolean, default false; a runner node in agent mode only
    prompt: ./prompts/set-up-cadence.md
    session: fresh:operate
```

```python
# hub/domain/graph/validation.py, beside _check_session_ref. Each refuses the mint.
# acts_on_hub on a hub node, a shell node, or a gate
# engineering:hub-steps-apart: the nodes that can share a session, by resuming one another or a declared session, either
# all act on the hub or none does. Judged over the whole graph, whatever any chunk is run as.
```

A node's judge, checks, and shell commands are launched as a builder's, with no hub credential, even on a node that acts
on the hub.

The graph check cannot see a chunk that changes graph, or one an operator restarts onto a node that runs no agent, from
which a plain resume takes whatever session came last. So the runner records `acts_on_hub` on each lease, and opens a
fresh session where the one it would resume was opened under the other value.

### A step's access

```python
@dataclass(frozen=True)
class StepGrant:                     # written with the step_starts row of the visit, in the same unit
    start_id: str                    # that row's id; the visit's chunk, node, and end are read from it
    run_as: RunAs
    user_id: UserId
    reach: Reach                     # the person's, met with the identity's if any, as both stood at the start
    hub_permissions: frozenset[Permission]
```

Only a step that acts on the hub, in a chunk not run as a builder, gets one. Such a step is refused on `PersonLeft` even
while `access.start_check` is `log`, so there is never a grant for someone who has left. Every attempt at the step
shares it, so a retry keeps the reach the step started with (`engineering:access-model/start-time-grant`). It ends with
its `step_starts` row, in the transaction that moves the chunk off the node, releases its route, stops, completes, or
restarts it. Every place a step starts ([`access-model`'s work.md](../access-model/spec/work.md) §Starting a step)
writes one.

## Interfaces

### Runner and hub

```http
POST /api/fleet/chunks/{chunk_id}/hub-access            # runner credential
{"route_token": "…"}                                     # proves it holds the chunk; no epoch is minted yet

200 {"token": "wfw_…", "tenant_id": "ten_…", "hub_url": "https://hub.example.com", "expires_at": "…"}
404 no-hub-access          # the visit has started and was given none: launch it as a builder
409 person-left            # the visit has no live start: launch nothing, and ask for the envelope again next tick
409 route-lost             # the chunk is no longer this runner's: the held-chunk pass lets it go, as today

POST /api/fleet/chunks/{chunk_id}/hub-access/renewals
{"route_token": "…"}
200 {"expires_at": "…"}  |  404  |  409
```

| Rule        | Value                                                                                                                                                                                 |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Token       | `wfw_` and 49 base62 characters, as a key's and a sentinel's; only its hash is stored                                                                                                 |
| Life        | 15 minutes from issue or renewal. The runner renews every 5 minutes while the session runs; a renewal after a lapse is accepted while the visit is open and the route is the runner's |
| Asked again | The earlier token of the same grant ends and a new one is issued. The runner keeps none on disk and asks at each launch or resume                                                     |
| Presented   | Accepted while the visit is open, the route it was issued under stands, and it has not expired. Otherwise `401 step-ended`                                                            |

`hub_url` is the one the runner reaches the hub at.

```python
Principal(user_id=grant.user_id, via=Agent(chunk_id, node_name, run_as), identity=…, reach=grant.reach,
          hub_permissions=grant.hub_permissions)
```

`wfw_` is resolved before `auth.mode` and the cookie are looked at, so an agent is never taken for the operator. With
sign-in off, its person is `operator`, whose reach is every verb and whose hub permissions are all of them, and an
identity narrows that as it does anyone's.

With it an agent passes every gate a member does. A hub-level route accepts it when `hub_permissions` allows;
`TenantBoundAdmitting` admits it in its own tenant only. `creation_refusal` of `epic:access-keys` and the approvals of
`epic:mcp-server` refuse it, since it is not a session, and `OwnGrant` covers its identity (`product:no-reserved-acts`).

### Which runners may take it

```text
RunnerRegistrationRequest.features: list[str] = []      # new; "hub-access" from a runner that implements this spec
```

A chunk not run as a builder, whose graph has a node that acts on the hub, is offered only to a runner that declares
`hub-access`; a claim without it is refused with the existing reason `capability`. A later change to the chunk's graph
or run-as that its runner cannot serve lets the chunk go or holds it at the next step by `access-model`'s rule, with
cause `runner-cannot-serve` in place of `person-left`, in the route's release and in the envelope's 409. `ChunkDetail`
and `ChunkSummary` carry `awaiting_runner: bool`, derived, and show it as waiting for a runner that can give agents
access, not as waiting for a person. A held one goes on when its runner declares the feature, or when someone detaches
it. Every runner in the tenant that declares it is eligible, whoever owns its machine (`product:runners-trusted`).

### Environment of a session

| Variable                                                                | Builder, judge, check, shell step | Agent-operator       |
| ----------------------------------------------------------------------- | --------------------------------- | -------------------- |
| `WR_FLEET=1`, which `ChildEnv.for_check` keeps                          | Set                               | Set                  |
| Everything set today                                                    | As today                          | As today             |
| `WH_TOKEN`, `WH_URL`, `WH_TENANT`                                       | Removed if inherited              | Set                  |
| The former names of `WH_URL` and `WH_TENANT`, while a client reads them | Removed if inherited              | Removed if inherited |

```text
engineering:fleet-session-credential. In `winter hub`, before any stored session or key is read:
  WR_FLEET unset               an ordinary machine; access-keys' order applies
  set, with WH_TOKEN           that token, for WH_URL and WH_TENANT alone. --hub-url, --tenant, or --as-key naming anything else exits 2
  set, without it              no credential is sent and no file is opened, so a hub with sign-in off, such as a
                               builder's own test hub, answers as today. On a 401, exit 1: "this step has no
                               access to the hub"
login, logout, and every key command exit 1 in either case.
```

The Python programs that read a stored sign-in, `winter-fleet runner init` and, until it leaves in 0.9, `blizzard hub`,
open none in a fleet session either. They take no `WH_TOKEN`: an agent-operator acts through `winter hub`.

The last two rows are applied after the `[runner.worker]` `env` and `env_file` overlay, so a host that sets `WH_URL` for
its workers does not redirect the token. The former names, which `foundation/setting_names.py` holds, go because a
client refuses to run when both spellings are set and differ. `WR_FLEET` and `WH_TOKEN` join the names the overlay may
not state. The mark is not one of the identity variables, which a takeover forwards and a check loses.

A takeover's shell gets neither `WR_FLEET` nor any of the last two rows: the person in it acts with their own sign-in.

OpenCode 2 runs sessions on a service of the machine's own, and starts a subagent's session without its parent's
environment. While `agent-access` is on, the driver applies the step's environment to each such session where it applies
the permission rules, and to those a resumed session already has before it prompts, so a subagent has its step's access
and no more. Until the driver's next look a new one has neither the mark nor the token
(`decision:agent-access/subagent-window`). Taking a session over replaces its environment, and its subagents', with that
of the shell it is opened from.

`wfw_` joins the token pattern `epic:access-keys` keeps in `foundation/`, which spans and logs are already cleaned by.
The runner replaces whatever the pattern matches in each binding's transcript normalizer, so its own page, what it
ships, and what its judge reads are all clean, and in artifacts, questions, and failure tails before they are stored.

### Choosing and showing

| Surface                                                                                                | Change                                                                                                  |
| ------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------- |
| `POST /chunks`, `POST /work-sources/{s}/items`, `POST /routines/{id}/run`, `PATCH /chunks/{id}`        | `run_as: RunAsRequest`, default builder; `403 may-not-run-as {verb, area}` names the first verb missing |
| `POST` and `PATCH` of a cadence, and `cadences[].run_as` in a configuration file                       | The same. In a file an identity is named by its name                                                    |
| `GET /run-as-choices?project={p}`                                                                      | What this caller may choose: builder, themselves, and the identities `may_act_as` allows                |
| `ChunkDetail`, `CadenceView`                                                                           | `run_as: RunAsView {kind, identity?}`, `run_as_editable: bool`                                          |
| `winter hub chunk ingest`, `chunk set`, `item create`, `routine run`, `cadence create`, `cadence edit` | `--run-as builder \| person \| NAME`; an identity called `builder` or `person` is named by its id       |
| `winter hub runner add`, `winter hub runner-host add`, and the board's Enroll dialog for a host        | Say that the machine will be trusted with the access of any work it runs, whoever's it is               |

Without `--project`, native `chunk ingest` and `item create` resolve named choices through
`GET /api/ingest-run-as-choices`. It requires `chunk:ingest` in at least one project and returns the same caller-limited
choices. The write resolves the destination separately and checks `chunk:ingest` in that project.

The options, the notice, and the shown lines are `winter hub`'s alone (`decision:new-client-commands`), and the parity
suite lists the options as the native client's own.

The board has no dialog that adds a host or a runner today. Enroll, which hands a host its token, is where it brings a
machine in, so the notice goes there, and on any add dialog a later change brings.

`RunAsRequest` is `{"kind": "builder" | "person" | "identity", "identity_id"?}`. `person` is whoever the work answers to
when a step starts, so promoting a chunk changes whom it acts for. The choice shows its steps: with no node that acts on
the hub in the chosen graph, or in any its edges lead to, the board says it changes nothing.

### Changing work that holds access

```python
# product:edits-held-to-reach. Each adds one condition to its gate: covers(by, run_grant(…)), as the grant stands now.
# Refusal: 403 outranked-by-work {run_as, verb, area}.
# While the person it answers to is no member, every one of these is refused until a handover.
# acts(graph): a node acting on the hub is in the graph, or in one it leads to through `to: graph:<name>` edges, followed
# to the end.
HELD = {
    # a promoted chunk that is not a builder, when acts() holds for its graph or for the one the act sends it to
    "chunk.restart", "chunk.edit: graph, intended migration, run_as", "chunk.group: into it",
    "chunk.requeue with a note", "decision.resolve with a note",
    "question.answer: whichever step asked (assume:answers-held)",
    # a cadence that is not a builder
    "cadence.edit", "cadence.enable",
    "routine.edit, scope.edit: used by such a cadence, its own project's",
    # a graph name that a chunk or cadence that is not a builder can reach: the one it is pinned to or its routine runs,
    # and every name those lead to. When acts() holds for the version before the act or for the one after it
    "graph.mint, graph.enable, graph.retire, graph follow-latest, the tenant's default graph and follow-latest",
}
```

`access-model`'s `hand_over` also needs `covers(actor, run_grant(run_as, to))` for each chunk and cadence it moves, so
nobody hands work to a hub administrator to gain what they hold.

Pausing, resuming, stopping, completing, requeueing without a note, and retiring take the gate's verb alone. The
configuration file's plan applies the same condition to each write. A runner's own requeue with a note carries
`by_user_id`; the hub drops the note and writes a `note-refused` event when that person is not covered, or when none is
named.

### What agents did

```http
GET /api/events?actor=agents | identity:aid_… | key:key_…      # fleet:view, anywhere
```

With `actor`, the feed is `acts`, newest first, as `EventView` rows of kind `act`, severity `info`, with an
`act: ActView` added. `agents` is the kind `agent`, and the kinds that later epics add for assistants and sentinels. An
act done with a key is found under that key, since a person may be typing. The other filters and the cursor apply as
they do today. Without `actor` the feed is unchanged. Later epics add `connection:` and `sentinel:`. The board's events
page has a picker for it, filled from `GET /api/events/actors` (`fleet:view`, anywhere → `[{actor, kind, name}]`), which
lists only those with an act the caller can see; the CLI has `winter hub events --actor …`. A chunk's `acts` show the
same rows.

## Flows

```mermaid
sequenceDiagram
    participant R as Runner
    participant H as Hub
    participant A as Agent-operator
    H->>H: the step starts: start check, StepGrant
    H-->>R: envelope, node.acts_on_hub
        R->>H: hub-access, before a lease is minted
    H-->>R: wfw_ token
    R->>A: mint the lease and launch with it
    A->>H: winter hub cadence create …
    H->>H: token → grant → Access → change and act, one unit
    loop every 5 min
        R->>H: renewal
    end
    A-->>R: done
    R->>H: completion
    H->>H: one unit: transition, grant ended
    A-xH: 401 step-ended
```

If the runner is told `404 no-hub-access` for a node marked `acts_on_hub`, it launches a builder. If it cannot reach the
hub for the token, it mints no lease and tries again at the next tick, so no attempt is spent. A dormant session is
resumed the same way: token first.

### Tracing

`TraceGatedFastAPI`'s principal check accepts a step token, and continues its `traceparent` only when the trace id is
`chunk_trace_id` of that token's chunk. Inside a fleet session `winter hub` opens its span under `WR_TRACEPARENT` and
posts it to the runner's receiver with the lease token, as `winter runner` does for a worker
(`engineering:hub-acts-in-step-trace`). Requests carry `blizzard.caller = "agent"` and `blizzard.chunk.id`, under the
prefix the trace dictionary uses when they land, as `access-model`'s do.

## Data

| Table                | Change                                                                                                                                                                                      |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `graph_nodes`        | `acts_on_hub` boolean, not null, default false. `NodeConfig.acts_on_hub` on the wire                                                                                                        |
| `chunks`, `cadences` | `run_as` `builder`, `person`, or `identity`, not null, default `builder`; `run_as_identity_id` null, set exactly when `identity`                                                            |
| `step_grants`        | New, `reach: chunk`: the fields of `StepGrant`, `reach` as JSON. PK `start_id`                                                                                                              |
| `step_tokens`        | New, `reach: chunk`: `token_hash` unique hub-wide, `start_id`, `route_id`, `runner_id`, `issued_at`, `expires_at`, `ended_at` null. Resolved through `HubScopedReads`, as a runner token is |

The hub's revisions form one line, so no two of these are built at once. They land in the order of their slices:
`graph_nodes`, `chunks` and `cadences`, `step_grants`, `step_tokens`.

An identity that live work or a cadence runs as is in use, and its removal is refused naming them. An act has
`via: "agent"`, `via_id` the chunk's id, and `via_name` the node's name.
