# Fixture format and apply

The fixture file, how `fixture apply` processes it, and the writers it feeds.

## System

```text
blizzard-mock-data fixture apply <file | dir>...
  0. target    the env's hub, forge, and stores ─► refused unless they are a feature env's own (engineering:env-only-targets)
  1. parse     each file ─► substitute ${VAR} ─► read `kind` ─► validate against that kind's model (file:line on refusal)
  2. order     sort files by kind: shell, codebase, backlog, graphs, gardening, runners, activity
  3. resolve   plain keys ─► the env's records (ledger, then the stores); graph node names ─► the chunk's graph
  4. plan      typed records ─► writes, each with one destination; existing keys compared, differences → unreconciled
  5. write     destinations in the order of Flows: each one's batch, recorded in the ledger as Flows says
```

Nothing is written, the ledger included, until steps 0 to 4 pass for every file given. An apply opens only the stores
its records are written to, so a shell with no people, such as the env shell (see the starter package), needs neither
store and applies before the env's runner has first started.

| Kind      | Holds                                                                                      | Written to                                                                               |
| --------- | ------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------- |
| shell     | forges, credentials, secrets, sources, repositories, projects, urgencies, settings; people | hub `config apply` (version 3) and secret API; hub store (people, invitations)           |
| codebase  | a repository's files and commit history                                                    | mock forge `POST /_seed/repos`                                                           |
| backlog   | labels, issues and their threads; hub-authored work items                                  | mock forge `POST /_seed/batch`; hub `POST /api/work-sources/hub/items`                   |
| graphs    | graph definitions                                                                          | hub `POST /api/graphs`                                                                   |
| gardening | scopes, routines, cadences; garden proposals                                               | hub `config apply`; hub store (proposals)                                                |
| runners   | hosts and runners, their presence, brakes, usage samples                                   | hub store                                                                                |
| activity  | chunks and their history; the event log                                                    | hub store; mock forge (pull requests, branches); runner store and session files (`self`) |

The engine runs steps 0, 2, and 5 and the ledger for every kind. Each kind's step-3 checks, step-4 plan, and writer sit
in a module of their own, which the engine calls by kind, so adding a kind changes no other kind's code.

Configuration-shaped records go through the hub's own `config apply`, secret API, graph API, and work-item API
(engineering:public-paths). The stores are written directly only for these, none of which has a public create path that
accepts a past state:

| Record                                                                | Its public path, and why it does not serve                                                           |
| --------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| people (`users`, `membership_facts`)                                  | sign-in creates a user, and only under OAuth; a feature env's hub runs `auth.mode = "none"`          |
| invitations                                                           | `POST /api/invitations` creates one now, with an expiry counted from now                             |
| garden proposals                                                      | a routine run, or `POST /api/projects/{project}/garden-proposals` as an operator, creates one now    |
| hosts and runners                                                     | `POST /api/hosts` and runner registration create one now, and registration needs a live runner       |
| chunks, with their history, leases, decisions, bounces, usage, events | `POST /api/chunks` creates a `not_ready` chunk now; every later state is minted by the fleet running |

## Domain

Every enum below mirrors a blizzard enum by value. mock-data depends on nothing from blizzard, so a new contract test,
run where blizzard is installed beside it as `tests/test_wire_parity.py` is, reads blizzard's symbols and fails when the
two differ: `get_args` for a `Literal`, the members for an enum. `UsageKind` is a PEP 695 `type` alias of a `Literal`,
whose own `get_args` is empty, so the test reads `get_args(UsageKind.__value__)`. mock-data's hand-kept `STATUSES` and
`ESCALATION_CAUSES` (`mock_data/domain/hub/chunk_seed.py`) move under the same test.

| Enum here         | Mirrors (blizzard)                                          | Values                                                                             |
| ----------------- | ----------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `Status`          | `foundation/chunk_status.py: ChunkStatus`                   | the nine derived statuses                                                          |
| `EscalationCause` | `foundation/escalation_causes.py: EscalationCause`          | every cause: `retries-exhausted`, `spend-cap`, `bounce-cap`, …                     |
| `Lever`           | `foundation/declared_lever.py: DeclaredLever`               | `floor`, `pace`, `utilization`, `budget`, `schedule`                               |
| `ClosureKind`     | `foundation/garden_proposals.py: GardenProposalClosureKind` | `passed`, `accepted`                                                               |
| `ItemOutcome`     | `foundation/garden_proposals.py: GardenProposalItemOutcome` | `minted`, `declined`                                                               |
| `Role`            | `auth_core/__init__.py: Role`                               | `guest`, `contributor`, `admin`: the membership roles; the test checks each exists |
| `MissReason`      | `foundation/subscription_miss.py: SampleMissReason`         | `credential_lapsed`, `credential_unreadable`, `endpoint_unreachable`, …            |
| `Priority`        | `foundation/work_items.py: WorkItemPriority`                | `low`, `normal`, `high`                                                            |
| `LandingPolicy`   | `foundation/landing_policy.py: LandingPolicy`               | `merge-on-checks`, `fast-forward`, `park`                                          |
| `UsageKind`       | `foundation/usage_kind.py: UsageKind` (a `type` alias)      | `spawn`, `resume`, `judge`                                                         |
| `VersionRefusal`  | `foundation/runner_version.py: VersionRefusalReason`        | `too-old`, `too-new`, `unversioned`                                                |
| `EventKind`       | `foundation/event_log.py: EventLogKind` (a `Literal`)       | every kind, each with the `EventLogSeverity` `EVENT_LOG_SEVERITY` maps it to       |

```python
Key = str                                    # [a-z0-9][a-z0-9-]*, unique within its kind in the env
When = str                                   # see Time

class Fixture(BaseModel, extra="forbid"):    # every model below is extra="forbid"
    fixture: Literal[1]
    kind: str
    name: str

# --- shell -----------------------------------------------------------------------------------------------
class Secret(Model):        name: str; value: str
class Person(Model):        key: Key; username: str; display_name: str; email: str; role: Role
                            # a `users` row, and a `membership_facts` row in the tenant with set_by "operator"
class Invitation(Model):    key: Key; email: str; role: Role; at: When; expires: When = "+7d"
                            # created_by "operator"; token_hash of a random token that is never issued
# Forge, Credential, WorkSource, Repository, Project, Urgency, Settings: the fields of blizzard's ForgeEntry,
# CredentialEntry, WorkSourceEntryV3, RepositoryEntryV3, ProjectDocument, UrgencyEntry, SettingsEntry
# (wire/config.py), field for field: the version-3 configuration document. slug is the key.

class ShellFixture(Fixture):
    kind: Literal["shell"]
    forges: list[Forge] = []; secrets: list[Secret] = []; credentials: list[Credential] = []
    work_sources: list[WorkSource] = []; repositories: list[Repository] = []; projects: list[Project] = []
    urgencies: list[Urgency] = []; urgency_order: list[str] = []; settings: Settings | None = None
    people: list[Person] = []; invitations: list[Invitation] = []

# --- codebase --------------------------------------------------------------------------------------------
class RepoRef(Model):       owner: str; name: str; default_branch: str
class Commit(Model):        message: str; author: Key; at: When; files: dict[str, str]   # path -> whole content

class CodebaseFixture(Fixture):
    kind: Literal["codebase"]; repo: RepoRef; history: list[Commit]                # oldest first

# --- backlog ---------------------------------------------------------------------------------------------
class RepoLabels(Model):    repo: Key; names: list[str]
class Comment(Model):       author: Key; at: When = "-1d"; body: Text
class Thread(Model):        generate: ThreadFiller
class Issue(Model):
    key: Key; repo: Key; title: str; body: Text; labels: list[str] = []; author: Key   # repo: a repository slug
    at: When = "-1d"; state: Literal["open", "closed"] = "open"
    state_reason: Literal["completed", "not_planned"] | None = None                  # closed only
    comments: list[Comment] | Thread = []
class HubItem(Model):
    key: Key; source: Literal["hub"]; project: Key; title: str; body: str
    stated_priority: Priority | None = None; urgency: Key | None = None

class BacklogFixture(Fixture):
    kind: Literal["backlog"]; labels: list[RepoLabels] = []; issues: list[Issue] = []; hub_items: list[HubItem] = []

# --- graphs ----------------------------------------------------------------------------------------------
class GraphDefinition(Model):
    definition: dict                         # a graph document; `name` required; posted as definition_yaml

class GraphsFixture(Fixture):
    kind: Literal["graphs"]; packaged: list[str] = []; graphs: list[GraphDefinition] = []

# --- gardening -------------------------------------------------------------------------------------------
# Scope, Routine, Cadence: the fields of blizzard's ScopeEntry, RoutineEntry, CadenceEntry; slug is the key.
class Closure(Model):       kind: ClosureKind; item_outcome: ItemOutcome | None = None; by: Key; at: When
                            # item_outcome required when kind is accepted, refused when passed
class Proposal(Model):      key: Key; routine: Key; class_: str = Field(alias="class"); at: When
                            title: str; body: Text; closure: Closure | None = None
                            # origin routine-run; project_id is the routine's project

class GardeningFixture(Fixture):
    kind: Literal["gardening"]
    scopes: list[Scope] = []; routines: list[Routine] = []; cadences: list[Cadence] = []; proposals: list[Proposal] = []

# --- runners ---------------------------------------------------------------------------------------------
Presence = Literal["online", "offline", "never-connected"]
class Subscription(Model):  slug: Key; name: str; provider: str
class Workspace(Model):     workspace_id: str; env_capacity: int
class Window(Model):        window: str; utilization_pct: float; resets_at: When
                            window_seconds: int | None = None   # derived from `window` when it reads as a duration
                                                                # (5h -> 18000, 7d -> 604800); else required, > 0
class UsageSample(Model):   subscription: Key; at: When; windows: list[Window]; fingerprint: str | None = None
                            # the latest sample: at most one per subscription of its holder
class UsageMiss(Model):     subscription: Key; at: When; reason: MissReason   # at most one per subscription
class Declining(Model):     lever: Lever; subscription: Key | None = None; detail: str; until: When | None = None
class Brake(Model):         at: When; by: Key | None = None; reason: str | None = None
class Capability(Model):    harness_id: str; version: str; default: bool = False; available: bool = True
                            supported_models: list[str] = []

class Host(Model):
    key: Key; name: str; presence: Presence; last_seen: When | None = None   # offline only
    workspaces: list[Workspace] = []
    subscriptions: list[Subscription] = []   # the roster its runners spend
    usage_samples: list[UsageSample] = []; usage_misses: list[UsageMiss] = []
                                             # host_external_usage(_misses): a hosted runner's usage reads here

class Binding(Model):       project: Key; workspace: str             # a workspace_id its host declares

class Runner(Model):
    key: Key; name: str; presence: Presence; last_seen: When | None = None   # offline only
    capabilities: list[Capability] = []
    gates: list[str] = []                    # node names it holds for a human decision
    version: str | None = None; version_refused: VersionRefusal | None = None
    declining: list[Declining] = []
    fleet_paused: Brake | None = None; local_paused: Brake | None = None; retired: Brake | None = None
    # A hosted runner sets `host`, `subscription`, `bindings`, and `agents`, and none of the host-less fields.
    host: Key | None = None
    subscription: Key | None = None          # one slug of its host's roster, spent by every binding
    bindings: list[Binding] = []             # the projects it serves through its host's workspaces
    agents: int | None = None                # > 0; shared by every binding
    # A host-less runner sets these, and none of the hosted fields.
    subscriptions: list[Subscription] | None = None   # None: none declared; []: a declared empty roster
    projects: list[Key] = []                 # the projects it serves
    usage_samples: list[UsageSample] = []; usage_misses: list[UsageMiss] = []   # runner_external_usage(_misses)

class RunnersFixture(Fixture):
    kind: Literal["runners"]; hosts: list[Host] = []; runners: list[Runner] = []

# --- activity --------------------------------------------------------------------------------------------
class Step(Model):          node: str; at: When                       # node checked against the chunk's graph
                            choice: str | None = None; reason: str | None = None
                            # the transition out of this step: choice defaults to the one choice of this node that
                            # leads to the next step's node, and is required where two do
class PullRequest(Model):
    repo: Key; branch: str; state: Literal["open", "merged", "closed"]; at: When | None = None
    checks: Literal["pending", "passed"] | None = None; title: str | None = None; body: Text | None = None
    commits: list[Commit] = []        # the codebase Commit; none declared: the apply writes one
class Artifact(Model):      name: str; kind: Literal["git_commit", "asset"]; node: str
                            repo: Key | None = None; branch: str | None = None; content: Text | None = None
class Usage(Model):         kind: UsageKind; node: str; model: str
                            input_tokens: int; output_tokens: int
                            cache_read_tokens: int = 0; cache_create_tokens: int = 0
                            cost_usd: float | None                    # None: cost-partial
                            estimated_cost_usd: float | None = None   # a subscription-priced turn's estimate
class Bounce(Model):        cause: str; at: When                      # a choice name of the land node, or poll-timeout
class Escalation(Model):    cause: EscalationCause; at: When; detail: str | None = None
class Answer(Model):        text: str; by: Key; at: When
class Question(Model):      text: str; options: list[str] = []; at: When = "-30m"; answer: Answer | None = None
class Decision(Model):      imposed_by: Key | None = None             # None: the graph's own human gate
                            # choices are the node's own, read from the chunk's graph
class Takeover(Model):      by: Key; at: When                         # open; self only
class Stop(Model):          at: When; by: Key

class ChunkBase(Model):
    key: Key; work: list[Key]                # issue or hub-item keys, at least one
    project: Key | None = None; graph: str | None = None; urgency: Key | None = None   # else from defaults
    repositories: list[Key] = []             # else the work items' repositories
    runner: Key | None = None                # a runner key, or `self`
    after: list[Key] = []                    # prerequisite chunks
    node: str | None = None; history: list[Step] = []
    pull_requests: list[PullRequest] = []; artifacts: list[Artifact] = []
    usage: list[Usage] | UsageFiller = []; bounces: list[Bounce] = []
    transcript: Transcript | None = None     # self only

class NotReady(ChunkBase):       status: Literal["not_ready"]
class Ready(ChunkBase):          status: Literal["ready"]
class Running(ChunkBase):        status: Literal["running"]; node: str; runner: Key
class Delivering(ChunkBase):     status: Literal["delivering"]; node: str; runner: Key
class Paused(ChunkBase):         status: Literal["paused"]; paused: Stop
class WaitingOnHuman(ChunkBase): status: Literal["waiting_on_human"]; node: str; runner: Key
                                 questions: list[Question] = []; decision: Decision | None = None
                                 # exactly one of: at least one question, or a decision
class NeedsHuman(ChunkBase):     status: Literal["needs_human"]; node: str; escalation: Escalation
                                 takeover: Takeover | None = None
class Done(ChunkBase):           status: Literal["done"]
class Stopped(ChunkBase):        status: Literal["stopped"]; stopped: Stop

Chunk = Annotated[NotReady | Ready | Running | Delivering | Paused | WaitingOnHuman | NeedsHuman | Done | Stopped,
                  Field(discriminator="status")]

class ChunkDefaults(Model): graph: str | None = None; project: Key | None = None; urgency: Key | None = None
class Event(Model):         key: Key | None = None                  # see Keys and references
                            kind: EventKind; at: When; chunk: Key | None = None; runner: Key | None = None
                            message: str = ""                       # "" is written as the kind's own phrase

class ActivityFixture(Fixture):
    kind: Literal["activity"]; defaults: ChunkDefaults | None = None
    chunks: list[Chunk] = []; events: list[Event] = []; generate: EventFiller | None = None

AnyFixture = Annotated[ShellFixture | CodebaseFixture | BacklogFixture | GraphsFixture
                       | GardeningFixture | RunnersFixture | ActivityFixture, Field(discriminator="kind")]
```

`Text` and the filler models are in Generated filler below.

Checks made in step 3, beyond the models:

- A runner with a `host` names one of its host's subscriptions as `subscription`, binds only workspaces its host
  declares, and sets none of `subscriptions`, `projects`, `usage_samples`, or `usage_misses`. A runner without one sets
  none of `subscription`, `bindings`, or `agents`. A usage sample or miss names a subscription of its holder's roster.
- A chunk's runner serves the chunk's project, through its `projects` or its `bindings`.
- An issue's labels are declared for its repository in the same apply or an earlier one.
- A `bounce-cap` escalation stands at the land node and follows more bounces, dated no later than it, than the land
  node's `bounce_cap` (five unless the graph says otherwise).
- A delivering chunk stands at the land node and has a pull request in every one of its repositories, at least one of
  them open. A chunk's repositories default to its work items' repositories.
- Every `node`, `history[].node`, and artifact `node` names a node of the chunk's graph, and every `history[].choice` a
  choice of its node; a bounce cause is a choice name of the graph's node with `action: land`, or `poll-timeout`, which
  the land node records when its poll times out. A decision sits at a human-judged node of the graph, or, when
  `imposed_by` names a runner, at a node among that runner's `gates`. A packaged graph whose node is renamed therefore
  refuses the fixture rather than seeding a chunk at a node that does not exist.
- A pull request's state agrees with the chunk's status and node: a merged pull request belongs to a chunk at or past
  its land node, dated no sooner than the chunk first enters it; an open one to a chunk at its land node that is not
  `done`, with checks absent or `pending`, in a repository that does not land `fast-forward`, which lands through no
  pull request; a closed one to a chunk neither `delivering` nor `done`. A merged or closed pull request has no
  `pending` checks. Failed checks are shown as a bounce in a chunk's history, never held on an open pull request,
  because the hub's land node answers a failed check at once.
- A pull request's repository is linked to the chunk's project; a chunk has at most one per repository, and no
  repository and branch is declared twice in the apply. A `git_commit` artifact names the repository and branch of one
  of the chunk's pull requests, whose `head_sha` it takes.
- A bounce is dated no later than a `needs_human` chunk's escalation or a `done` chunk's end, and, on a chunk that is
  neither, no later than the facts of the visit it stands at, since the bounce's lease would supersede them.
- A `waiting_on_human` chunk has an open question or a decision, exactly one, since an answered question no longer holds
  the status; a `running` chunk sits at a runner node. A chunk at a runner node, or `needs_human`, names a runner,
  except an unclaimed `paused` or `stopped` chunk at the graph's entry node. A `choice` leads to the next visit, and a
  done chunk's last step has a choice leading to `done`. History times strictly ascend and no status fact is dated
  before its visit. An artifact sits at a node the chunk visits, and an asset has `content`. A named runner is one the
  chunk's rows record, by a live route (every claimed status, `paused` among them) or a visit at a runner node; `work`
  and `after` name nothing twice.
- An issue's repository has exactly one work source linked to the chunk's project; a hub item is named alone; and no
  issue is held by two live chunks, in the apply or the env.
- A chunk adopting a hub item declares the graph and project the hub mints it on (the tenant's effective
  `default-delivery`, the item's `project`) and the item's urgency; a difference is refused.
- A `self` chunk's runner is the env's own; `transcript` and `takeover` are accepted on `self` chunks only, since only
  the env's runner serves them. Its project bindings and `transcripts_root` are the host file's, replaced by the
  runner's stored settings once it keeps them, as the runner reads them. `self` is refused when the env has no readable
  host file, runner id or runner store, when the runner has not registered with the target tenant (a tenant the apply
  would create included) or does not serve the chunk's project, or when it binds that project no workspace. A
  `transcript` or `takeover` needs a visit at a runner node to hang from, and a `waiting_on_human`, `needs_human` or
  `paused` `self` chunk at a hub node is refused, having left its runner lease. A `transcript` is refused when
  `transcripts_root` is blank or outside `$BLIZZARD_MOCK_SCRATCH_ROOT/<env>/` (engineering:env-only-targets).
- An event may name `self` too: it is written under the env runner's id and read back as `self`, and refused on the host
  file, runner id, runner store and registration conditions above. An event has no project, so the project and workspace
  conditions do not apply to it.

The models export a JSON Schema, published beside the library with a guide to writing fixtures, so an editor or an agent
validates a fixture while writing it.

### Keys and references

```yaml
issues:
  - key: checkout-500          # a record's own key, unique within its kind in the env
chunks:
  - work: [checkout-500]       # a reference is the plain key of a record of the kind the field names
    project: default           # slug-keyed records are referenced by slug
    runner: self               # reserved: the env's own runner, read from $BZ_RUNNER_RUNTIME's host file
people:
  - key: dana                  # resolved by username: a user the hub already holds is adopted, then compared
```

A reference resolves against the fixtures in the same apply first, then against what earlier applies left in the env.

An event is keyed like any other record, but its `key` is optional. One declared without it is keyed
`<fixture name>#<n>`, by its position from 1 in the fixture's `events`, which suits a log nobody edits mid-list; one
that must keep its identity while events are inserted before it declares a `key`. The `n`th event a filler generates is
keyed `<fixture name>#generated-<n>`, and the fixture's `name` is the `key` the filler's seed takes. These keys take the
apply's prefix as any other key does.

`--prefix p17-` rewrites, in every file of the apply, these fields and every reference to a record declared in the same
apply. A reference to a record the apply does not declare is not rewritten and resolves unprefixed against the env.

| Kind      | Rewritten                                                                                                                                                                                                                            |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| shell     | slugs of sources, repositories, projects, urgencies, credentials, and secrets; a repository's `repo` and its source's `locator` name; person `key`, `username`, and the local part of `email`; invitation `key` and email local part |
| codebase  | `repo.name`                                                                                                                                                                                                                          |
| backlog   | issue and hub-item `key`                                                                                                                                                                                                             |
| graphs    | graph `name` (packaged names are never rewritten)                                                                                                                                                                                    |
| gardening | slugs of scopes, routines, cadences; proposal `key`                                                                                                                                                                                  |
| runners   | host and runner `key` and `name`; subscription slugs                                                                                                                                                                                 |
| activity  | chunk and event `key`; a pull request's and a `git_commit` artifact's `branch`                                                                                                                                                       |

`urgency_order` and `settings` belong to the tenant, not to a record, so they have no key. An apply appends the
fixture's new urgencies to the end of the tenant's live order, in the fixture's order, and sends the whole live order;
it never reorders urgencies it did not create. `settings` is sent only by an apply with no prefix and only when the
fixture adopts the urgency it names; otherwise a declared setting that differs from the export is reported unreconciled.

A branch takes the prefix because every copy pushes to the env's shared repositories, where two copies would otherwise
collide on it. Forges, `api_base`, repository `owner`, and the reserved `self` are never rewritten, so every copy shares
the env's one mock forge and its one runner (product:fixture-targets). A prefixed repository therefore names its own
forge repository, `blizzard/p17-toy-api`, which its prefixed source reads; when no codebase fixture in the apply creates
it, the apply creates it with one initial commit. Issues, labels, pull requests, and artifacts name a repository by
slug, so they follow it.

### Tenants

`--tenant <name>` applies into a tenant other than the env's first. The apply looks the tenant up by name through
`GET /api/admin/tenants` and, when there is none, creates it through `POST /api/admin/tenants {name}`, the hub's own
route, which mints its packaged graphs and its `default` project as it does for any tenant. Blizzard does not refuse a
second tenant of the same name, so the apply records the tenant's id in the ledger under its name and finds it there on
a rerun. Every tenant call of the apply, into the env's first tenant included, sends that tenant's id in the
`X-Blizzard-Tenant` header: once a hub holds more than one open tenant, a tenant route called without it answers
`409 tenant_required`. A new tenant's `default` project and `standard` urgency are adopted as in Flows.

The apply resolves the name in order. First, the ledger's `tenant` row under that name, when its id is still an open
tenant. Next, the open tenants holding that name: exactly one is adopted and recorded, and more than one is refused,
naming their ids, since the apply never picks among them. Last, a tenant created under that name. The name lookup also
adopts a tenant a `reset --env` left behind once it deleted the ledger, and one an apply created but crashed before
recording. A ledger row whose tenant is no longer open is ignored.

An absent tenant is planned against what every new tenant holds: its `default` project, its `standard` urgency at the
head of the order, settings naming it the default, and the built-in `hub` source. `check` reports it as a prospective
tenant and creates nothing. `apply` makes every refusal from that plan first. Its first write creates the tenant, and
its ledger row follows. Then it plans again against the real tenant and applies that plan. A `422` refusal of the name
exits 2, because nothing has been created. This is the one exception to "nothing is written until steps 0 to 4 pass":
the second plan reads the real tenant, so a refusal there comes after the tenant exists and exits 4, as does any other
failure after the creation. A rerun adopts the tenant by name and records it.

### Variables

A string may hold `${NAME}`, replaced at parse time with the env variable of that name as `winter env --resolve <env>`
reports it (`BZ_FORGE_PORT`, `BZ_BASE_BRANCH`, …). An unset name refuses the fixture at its line. Nothing else is
expanded.

### Time

```yaml
at: -3h                        # relative to the apply instant: s, m, h, d; compound -2d4h
at: -2d+40m                    # an offset from an offset, for steps within one past moment
resets_at: +40m                # future instants, for windows and expiries
at: now
```

A relative time is resolved once, when its record is created, and never rewritten or compared again.

### Presence

```yaml
presence: online               # last_seen_at = registered_at = apply instant
presence: offline              # last_seen_at = -8h unless `last_seen` says otherwise; must be older than the cutoff
presence: never-connected      # added, never registered: registered_at and last_seen_at null
```

Presence applies to hosts and runners alike. Every seeded host and runner that has registered carries the `token_hash`
of a random token that is never issued, so it reads enrolled; a never-connected one carries none.

The hub reads a host or runner online while its `last_seen_at` is within the offline cutoff, the hub-wide setting
`runner_offline_after_seconds` (engineering:offline-cutoff-setting): an `INTEGER` key of pass lifetime in
`blizzard/src/blizzard/hub/config_keys.py`, default 300. It replaced the constant `STALE_AFTER`, which is deleted. Each
reader takes the cutoff through `LiveOfflineCutoff` (`hub/domain/runners/registration.py`), a seam over the hub's live
config source that resolves the setting with its default, once per pass or request, and passes it as the threshold:
`FleetService` (runner liveness, which the runners routes read through it, and
`RunnerRegistration.registration_changes`), `HostReportService` and `Host.report` (reconnect detection), and the hosts
route (`Host.online`, `Host.connection`). A feature env's hub sets it to 14400 (see the starter package), which is what
makes `online` last four hours (product:runner-presence). Step 3 reads the env's value through `GET /api/admin/settings`
to check an `offline` runner's `last_seen`.

A host-less runner's roster is read back through the runners API's `declared_subscriptions` (`GET /api/runners`): `null`
when the runner declared none, `[]` for a declared empty roster, and the declared roster otherwise. Its usage views
cannot tell the two apart, since both yield none while the runner has no samples, and step 3 refuses samples on a runner
with no roster.

A seeded runner never polls, so nothing it is declared to hold advances: its ready chunks stay ready, and its running
chunks keep their leases as seeded. The hub never releases a chunk from a runner on its own: no `RouteReleaseCause` is
driven by a runner's liveness, so a running chunk on a runner that reads offline stays running until someone acts. The
raised cutoff applies to every runner of the env's hub, its own included, which reads online for up to four hours after
it stops. A usage sample reads stale fifteen minutes after its `at` (`EXTERNAL_USAGE_STALE_AFTER`), so a seeded
subscription shows its utilization as stale after that.

The hub, not a runner, takes a chunk's turns at a node with `executor: hub`, every two seconds. A delivering chunk
therefore advances on its own: the apply arms the mock forge's `checks_pending` lever on every open pull request, scoped
by repository and number and with no expiry. The lever reads the pull request as `mergeable_state: blocked`, which the
land node answers with `pending`, so it polls in place. It does so until the node's `poll_timeout` (three hours on
`bas-dwf`), then answers `failure` and the chunk bounces as a real one would.

### Generated filler

```python
Text = str | TextFiller
class TextFiller(Model):        generate: ParagraphSpec
class ParagraphSpec(Model):     paragraphs: int = 1                   # 2 to 5 sentences each

class ThreadFiller(Model):      comments: int; authors: list[Key]     # people keys, taken in turn
                                # comment i is dated evenly between the issue's `at` and the apply instant
class UsageFiller(Model):       generate: UsageSpec
class UsageSpec(Model):         every: str; for_: str = Field(alias="for"); models: list[str]
                                cost_per_call: tuple[float, float]    # each row's cost drawn uniformly in the range
                                # one row per `every` across `for`, ending at the apply instant; kind spawn for the
                                # first row and resume after; node the last runner node the chunk visited (its `node`
                                # whenever that is one); input_tokens 20,000-200,000 and
                                # output_tokens 1,000-20,000 drawn uniformly; cache tokens 0; models taken in turn
class EventFiller(Model):       count: int; over: str; severities: dict[EventLogSeverity, float]   # weights, sum 1
                                # each event's severity drawn by weight, then a kind of that severity drawn
                                # uniformly among the kinds the tenant log records (Flows); `at` drawn
                                # uniformly over `over`, ending at the apply instant; no chunk or runner; message the kind's own phrase
class Turn(Model):              role: Literal["user", "assistant"]; text: str
class TranscriptSpec(Model):    turns: int; tool_use: float = 0.3     # share of assistant turns that call a tool
class Transcript(Model):        generate: TranscriptSpec | None = None; then: list[Turn] = []; finalized: bool = False
```

```yaml
transcript:
  generate: {turns: 40, tool_use: 0.3}   # alternating turns; 30% of assistant turns call a tool and get a result
  then:                                  # spelled-out turns appended after the generated ones
    - {role: assistant, text: "Tests pass locally. Opening the pull request."}
  finalized: false
comments:
  generate: {comments: 12, authors: [lee, sam, dana]}
usage:
  generate: {every: 1h, for: 7d, models: [claude-sonnet-5-5], cost_per_call: [0.02, 0.40]}
body:
  generate: {paragraphs: 3}
generate:                                # activity's event filler
  {count: 30, over: 2d, severities: {info: 0.6, warning: 0.3, critical: 0.1}}
```

- Each generator's seed is `hash(seed, prefix, key, field)`; `--seed N` sets the first, default 1. Same inputs, same
  output, byte for byte.
- A transcript's turns are written to one session file under the env's transcripts root, which the runner panel reads
  them from; the store holds no turns. Its `transcript_segments` row is written the way `scenario fleet` writes one
  (`mock_data/domain/runner/transcript_segment_seed.py`): one segment per lease, a finalized one closed with its final
  marker acknowledged. The session id, which names the file, derives from the chunk's, and the file's content from the
  filler's inputs, the chunk id and the ledger's `created_at`, so a retry rebuilds the same bytes.

## Interfaces

### CLI

```text
blizzard-mock-data fixture apply <file | dir>... --env <name>
    [--prefix P] [--seed N] [--tenant T] [--report text|json]
blizzard-mock-data fixture check <file | dir>... --env <name>   # steps 0 to 4 only; writes nothing
blizzard-mock-data fixture schema                   # prints the JSON Schema
blizzard-mock-data reset --env <name>               # see Reset
blizzard-mock-data reset --store hub|runner (--url U | --dir D)
                                                    # unchanged: one store, to its boundary; no ledger, forge, or runner
blizzard-mock-data starter --env <name>             # see the starter package

exit 0  done; nothing unreconciled
exit 2  refused before any write (a target, a parse, a check, a service that is not up)
exit 3  done; some records unreconciled
exit 4  a write failed after writes began; what was written stays, and rerunning the same command finishes it
```

- These replace today's stubs: `fixture apply NAME [--version]` becomes the verb above, and `fixture list` is removed.
- `--env` is required and is the only way to name a target. It resolves every target from `winter env --resolve <name>`;
  without `--resolve`, `BZ_HUB_RUNTIME` and `BZ_RUNNER_RUNTIME` print as placeholders. It never falls back to
  `$DATABASE_URL`, which in a feature env names the env's Postgres, not its hub store. A directory is applied as every
  `*.yaml` in it.
- Step 0 refuses any hub or forge address that is not the env's own loopback port and any store outside the env's
  runtime directories (engineering:env-only-targets).
- A feature env's hub runs with `auth.mode = "none"`, so the apply calls its API with no credential, as `hub-host.sh`'s
  `config apply` does today. Step 0 calls `GET /api/me` with no credential and refuses a hub that answers 401, which
  also keeps the hosted hub out of reach. It reads `config:edit`, `graph:edit`, and `chunk:control` from the target
  tenant's entry in the response's `tenants[]`, and refuses when one is missing. It also refuses unless the response
  reports `hub_admin: true`, the hub administrator who holds the hub-level permissions an apply's other routes need:
  `settings:admin` for `GET /api/admin/settings`, and `tenant:admin` for `GET` and `POST /api/admin/tenants` under
  `--tenant` and for `reset --env`'s `POST /api/admin/graphs/sync`. Those are not in `tenants[]`. Under
  `auth.mode = "none"` the implicit operator is a hub administrator.

### Reset

```text
blizzard-mock-data reset --env <name>
  0. target     as fixture apply's step 0; the env's hub, forge, and runner must answer, else exit 2 naming the service
  1. stores     the hub store to its reset boundary; its hub_event_log rows deleted; every work_item_sequence.next_ref
                set to 1; the ledger deleted
  2. origins    the fixture workspace minted again, as `blizzard-mock-fixture reset --env <name>` does, with
                $BZ_WORKSPACE_DIR as its winter source; the harness fence marker written in $BZ_WORKSPACE_ROOT
  3. forge      POST /_seed/reset
  4. graphs     POST /api/admin/graphs/sync          # the hub store's reset deleted the packaged graphs
  5. env shell  fixture apply <blizzard-mock>/fixtures/env/shell.yaml --env <name>
  6. runner     winter service restart <name>/runner  # runner init --allow-readd re-adds its host under a new id
                wait until the hub store holds the id the host file names, registered; at most 120 s, else exit 4
```

The reset boundary keeps the hub's global tables (`mock_data/domain/seeding.py`), so people, tenants, memberships, and
hub-wide settings outlive a reset, the env's offline cutoff among them, and so does each tenant's `default` project and
default urgency as last edited (product:starter-world). Step 1 deletes `hub_event_log` too, although it is global,
because the activity kind writes it and a second starter run must not show the first one's events. Flows says how an
apply meets a kept person.

A tenant an earlier `--tenant` apply created is kept, with its `default` project and urgency, and step 4 re-mints its
packaged graphs. Once the hub holds two open tenants, a tenant call with no `X-Blizzard-Tenant` header answers
`409 tenant_required`; an apply always sends the header. Deleting such a tenant is the product's own route,
`DELETE /api/admin/tenants/{tenant_id}`.

Step 1 deletes every work item, so setting each source's `next_ref` back to 1, the value a new tenant's `hub` row starts
at, repeats no ref, and the starter's hub item reads `hub#1` on every run. `/_seed/reset` does the same for the forge's
per-repository issue and pull request numbers.

Minting the fixture workspace deletes `$BLIZZARD_MOCK_SCRATCH_ROOT/<name>/` whole: every branch and every merge a chunk
or a fixture pushed, every repository `/_seed/repos` created, and the runner's workspace. The toy repositories come back
with their seed history. On an env whose fixture was never minted, step 2 is what creates the origins the env shell's
sources and repositories name. The marker is the `.blizzard-mock-harness-fence` file the mock harness's fence looks for,
so a runner an agent resumes runs the mock harness. Step 3 follows step 2, because `/_seed/reset` also drops the forge's
cached repositories, so the forge reads the new origins.

The runner store is not emptied. From step 1 the hub no longer knows the runner's token, so the running runner claims
nothing. At step 6, `runner init --allow-readd` (the workspace's
`.winter/config/winter-service-process-compose/runner-host.sh`) adds its host again, which sets the old store aside, so
the runner starts on an empty store under its new id. The reset leaves the env's runner unpaused.

`POST /api/admin/graphs/sync` answers `200` whatever happens; a body with `ok: false` exits 4, naming each tenant and
graph whose entry is `failed`. A failure at step 5 exits with the apply's code. Rerunning `reset --env` after an exit 4
finishes it, since every step is idempotent.

### Report

```json
{
  "created":   {"chunk": 21, "issue": 27, "runner": 8, "project": 1},
  "unchanged": {"graph": 1},
  "unreconciled": [
    {"kind": "chunk", "key": "checkout-500", "field": "status", "env": "running", "fixture": "done"}
  ],
  "seconds": 4.2
}
```

A record whose key the env already holds is compared on every field the fixture declares, generated text as the apply
would generate it, except relative and generated times, which are fixed when the record is created. Any difference is
reported unreconciled, naming the field, and nothing is written for it (product:fixture-reconcile); its `env` is the
value the env holds, as the export, the store, or the forge reports it. Config records are compared against
`GET /api/config/export?version=3`, and forge items against `POST /_seed/batch` with `check`, one request per batch,
which writes nothing and maps each field the forge holds otherwise to the value it holds. So a first apply sends each
forge batch twice, with `check` in step 4 and with its absent items in step 5, and a rerun that finds every key sends
only the `check`. A graph is compared against the tenant's effective graph of that name: `GET /api/graphs` marks the
newest non-retired version of each name `effective`, and `GET /api/graphs/{graph_id}` reads it. A repository is compared
on its commit history, by each commit's message, author, and files, through `POST /_seed/repos` with `check`. A pull
request is compared through the same `check` as the forge's other items. One the forge holds otherwise on a chunk still
to be written leaves that chunk, and every new chunk `after` it, unwritten and unreconciled; on a held chunk, a declared
pull request the forge lacks is a difference. A held chunk's bounces are compared by cause and absolute time, and only
when the fixture declares `bounces`; the commit pointers and hub-node assets the hub's polling or the apply adds are not
differences.

### Mock forge seed routes

```text
POST /_seed/repos     {owner, name, default_branch, history: [{message, author, at, files: {path: content}}],
                       check?: bool}
                      201 created | 200 the repo exists with the same history | 409 it exists with a different history
                      # history is each commit's message, author, and files, in order; dates are not compared;
                      # merge commits on the first-parent line after the declared history are not a difference
                      # with check, nothing is written, and the route answers the code it would
POST /_seed/batch     {items: [Item], check?: bool}
                      200 {results: [{key, number?, head_sha?, merge_commit_sha?, created: bool,
                      differs?: {field: held}}]}; a pull's result carries its branch head_sha and, once merged, the
                      merge_commit_sha its merge put on base. An item whose key exists is skipped, and its result still
                      carries the number, head_sha and merge_commit_sha the key holds, and maps in differs each field
                      it holds otherwise to the value it holds (an issue's comments compared as one thread, in order,
                      whose held value is the issue's comment count; `at` never). With check, nothing is written: an
                      absent item answers created
POST /_seed/reset     empties the forge's state: every issue, pull request, comment, label, check run, commit status,
                      App installation and token, lever, and seed key, whoever made them; each repository's issue and
                      pull request counter, so numbering starts again at 1; and its cache of opened repositories.
                      It writes no git: reset --env mints the origins again first
```

```text
Item = {op: "label",   repo, name, color?}
     | {op: "issue",   key, repo, title, body, labels, author, at, state, state_reason?}
     | {op: "comment", issue_key, author, at, body}
     | {op: "pull",    key, repo, branch, base, title, body, author, at, state: open|merged|closed,
                       commits: [{message, author, at, files: {path: content}}],
                       checks?: pending|passed}         # pending sets the checks_pending lever on it
```

An issue's and a pull's key is its `key`, and a label's is `<repo>/<name>`. An activity pull request's key is
`<chunk key>/<repository>`, which no fixture key can spell, so it never meets an issue's key in the repository's one
seed-key namespace. It has no ledger row: the forge's seed key is authoritative, and an apply stopped between the forge
write and the store write finishes on a rerun, taking `number`, `head_sha` and `merge_commit_sha` from the `check`
answer. A pull request is created only with its chunk. A comment has no key of its own: it travels in the same request
as its issue, and its result is its issue's. The forge writes each request whole or not at all, a `pull`'s branch and
commits included, so a request that fails leaves none of its items.

For `pull`, the forge writes `commits` onto `branch` in the bare origin, starting from `base`'s head, so the branch and
the pull request agree (product:one-world), and returns the branch's `head_sha`. A merged pull request is merged into
`base` by the forge's own merge, and its result also carries that merge's `merge_commit_sha`. When an activity chunk
declares no commits for a pull request, the apply writes one commit touching `.blizzard-fixture/<chunk key>`, so every
branch has a change to show. Its title defaults to the branch, and its body and author to constants, so a later apply
compares it the same. Its `base` is the project's `repository_branches` override, else the repository's `base_branch`,
and every open pull request is sent with `checks: pending`, declared or not, since the forge's default is `passed` and
the hub would merge it.

All three routes are new, and are mounted on the forge's control plane beside `/_levers`. The forge's issue, pull
request, comment, label, check run, commit status, App installation and token, lever, and seed-key state, with each
repository's counter, moves from memory to `$BZ_FORGE_RUNTIME/forge.db`, so what a fixture created outlives a forge
restart (product:one-world). `BZ_FORGE_RUNTIME` is a new feature-env variable, the env's `.winter/state/forge`, beside
`BZ_HUB_RUNTIME` and `BZ_RUNNER_RUNTIME` and outside the fixture workspace's scratch directory, which a re-mint deletes.
A forge started without it keeps its state in memory, as every forge does today. Levers are included: a pull request
whose `checks_pending` lever a restart dropped would read clean, and the hub would merge it. The request journal and the
rate-limit ledger stay in memory: they are test plumbing, and a restart that clears them changes no world.

## Flows

```mermaid
sequenceDiagram
  participant CLI as fixture apply
  participant L as ledger
  participant H as hub
  participant F as mock forge
  participant S as hub/runner stores
  CLI->>CLI: target, parse, order
  CLI->>L: resolve: read every key the files name, pending rows included (one query)
  CLI->>CLI: plan (no writes yet)
  CLI->>H: GET /api/config/export?version=3
  CLI->>H: create absent secrets through the secret API
  CLI->>H: config apply: the shell's absent records, and the adopted tenant defaults
  CLI->>F: POST /_seed/repos, POST /_seed/batch (absent keys only)
  CLI->>H: POST /api/graphs (absent only)
  CLI->>H: config apply: the gardening's absent records
  CLI->>H: POST hub items (absent only), each after its pending ledger row
  CLI->>S: per store: pending ledger rows, one transaction of batched inserts, rows marked done
  CLI-->>CLI: report
```

- **Ledger timing.** The ledger is its own sqlite file and never shares a transaction with a store: a store may be
  postgres, and a sqlite store runs in WAL mode, where a transaction across attached databases is not atomic. Before a
  store batch, step 5 commits that batch's ledger rows with their `minted_id` already chosen and `state = pending`; it
  then commits the store batch in one transaction, then marks the rows `done`. Step 3 reads a pending row left by an
  earlier apply as held under its `minted_id` when the store holds that id, and as to be created under it otherwise;
  step 5 marks it `done` with the batch that writes or confirms it. `fixture check` reads pending rows the same way and
  writes none. Config records, the forge's seed keys, and graphs need no pending row: the export, the forge, and the
  graph list are authoritative by key, so a key one of them holds but the ledger lacks is recorded, not created again.
  An apply cut short at any point is finished by running it again.
- **Hub-item recovery.** A hub item's id is minted by the hub, so its row is written `pending` before its `POST`, with
  no `minted_id` and with `after_ref` set to the tenant's `hub` counter (`work_item_sequence.next_ref`) read just
  before. Step 3 resolves such a row against the hub store's `work_items`: the candidates are the rows of the tenant's
  `hub` source whose `ref` is at least `after_ref`, in the item's project, with the item's title and body, that no other
  ledger row records. Title and body alone do not identify an item, since `--prefix` rewrites neither and every copy of
  a backlog shares them.
  - Exactly one: it is recorded, with the chunk that holds it in `chunk_work_refs` as the minted chunk.
  - None: the item is posted again.
  - More than one: step 3 refuses, exit 2, naming the key and the candidates' refs.
- **Write order.** Graphs are posted before any config record that names a graph, so the gardening's routines go in a
  second `config apply` after `POST /api/graphs`.
- **Tenant defaults.** Every new tenant holds a project `default` and an urgency `standard`, which its `default_urgency`
  setting names. A shell fixture that declares either adopts it: the first apply sends the declared fields as an edit
  through `config apply` and records the key, after which it is compared like any other. These, the `settings` naming
  the adopted urgency, and the chunk a hub item mints, which an apply finishes creating, are the only records an apply
  writes over.
- **People.** A person is a `users` row and a `membership_facts` row in the tenant, with the declared `role` and
  `set_by` `operator`, and no sign-in (`decision:advanced-mocking/people-without-sign-in`). Step 3 resolves a person by
  `username` against `users`: a user the hub holds is adopted and compared, and a membership the tenant lacks is added.
  `users.email` is unique where set, so step 3 refuses a person whose email a user under another username holds, naming
  both usernames.
- Secrets are created before `config apply`, which refuses a document naming a secret that is not yet active.
- A key the ledger holds whose record its store or the forge no longer has is dropped and its record created again. A
  fixture workspace minted again by hand, with `blizzard-mock-fixture reset`, deletes the forge's git but not its state,
  so the forge then holds pull requests whose branches are gone; `reset --env` is how an env's forge starts over.
- A graph is matched by `name` against the tenant's effective graph of that name. Every `POST /api/graphs` mints a new
  immutable version, so a graph whose name exists is never posted again; a differing `definition_yaml` is reported
  unreconciled. A packaged graph is never posted; naming it only lets references resolve.
- **Hub items.** `POST /api/work-sources/hub/items?project=<project>` mints the item and its `not_ready` chunk on the
  tenant's effective `default-delivery` graph, with the item's urgency. An activity chunk whose `work` is that one hub
  item does not insert a chunk: it adopts the minted one, recorded under its own key, and writes its declared status,
  node, and runner onto it in the same apply.
- **Ingest.** Ingest refuses, with `409` (`IngestConflict`), an issue a live chunk holds in `chunk_work_refs`, which
  every chunk the apply writes does for its work. A done or stopped chunk no longer holds its issue, so the issue behind
  one must be closed on the forge or a later ingest mints a second chunk. A done chunk's issue is closed `completed`, as
  blizzard's closer closes it; a stopped chunk's is closed `not_planned`, a convention of the fixtures, since blizzard
  closes nothing on a stop. Step 3 refuses an open issue behind either. The chunk's work ref names the work source whose
  `locator` is the issue's repository's `owner/repo`. Nothing ingests a forge issue unprompted, so an issue no chunk
  names stays uningested.
- **Delivery.** The hub finds what to land through a chunk's `git_commit` artifacts, each `branch:<sha>`; a chunk with
  none lands as having no code. So for every open or merged pull request, whatever its chunk's status, the apply writes
  a `git_commit` artifact whose data is `<branch>:<head_sha>`, unless a declared one names its repository and branch, at
  the last runner visit before the land visit, else at the land visit. It uses the `head_sha` the forge returned, with
  `forge` the origin URL `<api_base>/<owner>/<repo>.git` under the `api_base` of the repository's forge record, and
  `repo` its `owner/repo`, translated from the fixture's repository slug. Each also gets its `delivery-pr/<repo>/<n>`
  marker, whose `url` is `<api_base>/<owner>/<repo>/pull/<n>`, since the board lists pull requests only from those. A
  merged one also gets its `delivery_repo_landed` row and its merged marker, an asset artifact named `merged/<repo>`,
  each holding the `merge_commit_sha` the forge returned, the landed revision a real hub records, never the branch tip.
  It lands at its `at`, else when its chunk left the land visit, else when it entered it. A merged pull request's `at`
  falls in a land visit: a chunk with no history enters its current node no later than its earliest one, and one dated
  before its chunk first enters a land node, its bounces placed, is refused at its line. A done chunk gets its
  `delivery_landed` row, and one `work_item_closures` row per forge issue. A done hub item gets a pending
  `close_intents` row instead, which the hub's close drain takes to close the item and write its closure; a closure row
  alone would leave the item open beside a terminal closure. A chunk with a landing that is not done, `stopped`
  included, gets a `skipped` closure per forge issue, with the hub's own "no closer" reason, as a hub with close writes
  off leaves it: a pending intent would close an issue the fixture declares open. A hub item it works gets a pending
  `close_intents` row instead, as on a done chunk, since the hub always binds a hub item's closer; the drain then closes
  that item. A delivering chunk keeps its route live. Each bounce writes the land node's `bounce-envelope` artifact at
  the land node. The forge holds the open pull requests' checks pending, as in Presence.
- **Bounce epochs.** A bounce takes a lease epoch the hub owns and synthesizes no transition. It shares the epoch of the
  declared land visit it falls in when that visit left by its choice (`failure` for `poll-timeout`), and a `bounce-cap`
  chunk's last bounce shares the escalation's. Any other bounce takes its own epoch, in date order among the visits. The
  visit a chunk not done stands at always holds the newest epoch, or the hub never polls it, so it is entered at the
  latest bounce of an epoch of its own when that is later than declared, and a bounce that would push it past the
  chunk's own status facts is refused at its line. A chunk is minted no later than its first bounce or merged pull
  request.
- **A held issue is located by its ledger row,** whose `minted_id` is `<owner>/<repo>#<number>`, since forge issue
  numbers repeat across repositories. A bare-number row an older build left is rewritten by the next backlog apply that
  declares the issue; a chunk naming one its apply does not declare is refused, saying to re-apply the backlog. Issues
  the ledger holds are probed through `POST /_seed/batch` with `check`, one request per batch and only for chunks about
  to be created, so a done or stopped chunk is refused when the forge holds its issue open.
- **Mint instant.** A chunk is minted at its first dated fact, or the apply instant when it has none. If its first
  source's link is newer than that and its project is not, an undated chunk is minted at the link's instant, and a dated
  one just before its project was created, which keeps its history in order and which `hub:chunk-sources-linked` does
  not judge. The instants are read after `config apply`.
- **Adoption writes only onto a chunk still as the hub minted it.** With no `done` ledger row for the chunk's key, a
  minted chunk untouched since gets its declared state, one that already matches is recorded, and any other is
  unreconciled. This covers a stop before or after the store commit and a person having moved the chunk, without an
  extra marker; a pending row is no proof, because the hub made the chunk before the apply wrote anything.
- **Hub-item adoption is part of creation.** The hub item's key is recorded when the hub confirms it, with the minted
  chunk's id. The adopting chunk's key is recorded only with the store batch that writes its declared state. A rerun
  that finds the hub item's key without the chunk's finds the minted chunk through it and writes the state then, so an
  apply cut short between the two is finished by running it again.
- **Invariants.** An applied world passes `blizzard dev check-invariants`. Every history step and the current node carry
  their own lease epoch, owned by the chunk's runner, or by the hub coordinator at a node with `executor: hub`. Every
  landing is written with no `repository_id`: none is dated after the apply instant, and its project's link to the
  repository may be newer than it.
- A failure in one writer stops the apply with exit 4. Writes already made stay, with their ledger rows, and the next
  apply skips them.
- A bounce row's envelope, which the store requires, is written as the land node's answer for its cause: `unlanded`
  lists the chunk's pull requests not landed by the bounce, and `action` is `land` with the choice and no log artifact,
  or null with the hub's timeout text as `diagnostic` for `poll-timeout`; an event with no message is written with its
  kind's phrase.
- **Usage placement.** A written-out usage row belongs to the chunk's last visit at its `node`, taking that visit's
  epoch and runner, dated when the visit began. Generated usage sits at the last runner node the chunk visited and ends
  at the apply instant. A row's runner is required and the hub runs no model, so usage at a node the chunk never visits
  or one with `executor: hub`, and generated usage on a chunk with no runner visit, are refused at their line, as is a
  filler with an invalid or zero `every` or an invalid or negative `for`. Usage never moves a chunk's mint instant.
- **Event log.** An event naming a chunk or runner, and every kind a tenant logs, goes to `event_log`; a hub-level kind
  naming neither goes to `hub_event_log`. The filler draws no hub-level kind: its events name nothing, the hub's events
  API reads `event_log` alone, and the hub reads `hub_event_log`'s newest export rows back as its own export state. Nor
  does it draw `needs-human`, which the hub only projects from open escalations and never records. An event naming a
  chunk the ledger records and the store has lost is refused at its line.
- **A held event is located by its `detail`.** Both event tables number their rows themselves, so no row id can be
  recorded before the store commit. The ledger's `minted_id` is a minted `evt_` id, and the row carries it as its whole
  `detail`, `{"fixture_event":"<id>"}`. A pending ledger row whose event the store holds is adopted, one it lacks is
  written under the same id, and a `done` row whose event is gone is written again under a new id.
- An apply that names `self`, on a chunk or an event, and has a hub-store or mirror write to make engages the env
  runner's local pause before any other effect, `config apply` included, unless it is already engaged, so the runner
  claims none of the chunks the apply creates. The pause and its report to the hub are one write, as the runner's own
  pause makes them. The pause stays engaged. The runner store's shape is checked in the plan, before any write.
- **The `self` mirror** is written after the hub store batch; its rows are under The `self` mirror, below.
- **Batching.** Rows reach a store in multi-row inserts of at most the store's parameter limit, inside one transaction
  per store; what the env already holds is read with one query per table; the schema is checked once per table; the
  forge takes each batch in one request, a batch holding at most a fixed number of items and an issue travelling with
  all its comments, so an issue whose own thread exceeds that number travels alone in a request of its own; counters a
  write must advance, such as a runner's outbox sequence, are reserved for the whole batch at once. Secrets, graphs, and
  hub items are posted one per request, as the hub's routes take them (engineering:bulk-apply).

### The `self` mirror

The mirror is written after the hub store batch, each session file before the rows that name it. Each `self` chunk with
a visit at a runner node leaves one lease at its newest such visit, with a session id and an env binding naming the host
file's workspace for its project (as its hub route does) and an environment no workspace declares:

| Status                          | Lease                            | Beside it                                             | Env binding |
| ------------------------------- | -------------------------------- | ----------------------------------------------------- | ----------- |
| `waiting_on_human`, questions   | open                             | an ask and park per open question, under the hub's id | held        |
| `waiting_on_human`, decision    | closed `parked`                  |                                                       | held        |
| `needs_human`                   | closed `escalated`, with a cause | the declared takeover, open                           | held        |
| `running`, `paused`             | open, with no process            | an open pause park                                    | held        |
| `delivering`                    | closed `transitioned`            |                                                       | held        |
| `done`                          | closed `transitioned`            |                                                       | released    |
| `stopped`, `ready`, `not_ready` | closed `released`                |                                                       | released    |

A mirror has a ledger row of its own (`kind` `chunk`, `store` `runner`, `minted_id` the lease's), so a stop at any
boundary is finished by a rerun. A held mirror that differs is reported on the `chunk` record as `transcript.finalized`,
`transcript`, `takeover` or `takeover.at`, and nothing is written for that chunk; a `transcript` or `takeover` declared
`null` differs from a held one. A mirror or session file the env has lost is written again, only while the chunk's hub
side matches its declaration.

## Data

```sql
-- $BZ_HUB_RUNTIME/fixtures/ledger.db
CREATE TABLE fixture_keys (
  tenant_id  TEXT NOT NULL,          -- the tenant owning the row; '' for an env-global row
  kind       TEXT NOT NULL,          -- tenant, issue, chunk, runner, ...
  key        TEXT NOT NULL,          -- prefix included
  store      TEXT NOT NULL,          -- hub | runner | forge
  minted_id  TEXT,                   -- ch_..., an issue's <owner>/<repo>#<number>, ...; null only on a pending hub item
  after_ref  INTEGER,                -- a pending hub item: the tenant's hub counter read before its POST
  state      TEXT NOT NULL CHECK (state IN ('pending', 'done')),
  created_at TEXT NOT NULL,
  PRIMARY KEY (tenant_id, kind, key, store)
);
```

A hub-store row carries the id of the tenant it was applied into, so two tenants' rows under the same key coexist. The
mock forge is shared by every tenant, so its rows carry `''`. So does a `tenant` row (`kind = tenant`, `key` the name,
`minted_id` the tenant's id), since it names a tenant rather than belonging to one. A ledger written before the
`tenant_id` column is read unchanged: its hub rows belong to the env's first tenant and its forge rows to `''`. An apply
migrates the ledger to this shape in one transaction before its first ledger write.

`reset` deletes the ledger with the stores and calls the forge's `/_seed/reset`, so an empty env holds no record of
earlier applies (product:starter-world).
