# Definition

What a sentinel is, and the one form it is written in. `Principal`, `Reach`, `Access`, `StartCheck`, `Act`, and
`may_act_as` are [`epic:access-model`'s](../../access-model/spec/reach.md). Paths are relative to Winter Fleet's
`src/winter_fleet/`.

## The file

```yaml
name: gardener                       # slug, unique among the tenant's live sentinels; not reports, conversations, or new
lifetime_scope: project              # tenant | project
acts_as: gardener                    # an automation identity's name
wake:                                # at least one; each at most once
  - garden.proposal.raised
  - chunk.awaiting-promotion
  - chunk.escalated
  - question.asked
  - gate.opened
  - chunk.delivered
  - every: 60m                       # Spacing.parse of a cadence: whole m, h, or d, from 1 minute to 365d
session:                             # exactly a graph's `sessions:` entry
  model: ["blizzard:advanced"]
  effort: high
  harnesses: [claude-code]
  rotate: { max_context_tokens: 250000 }
  compaction_window: auto
event_time_limit: 30m                # 1m to 24h
spend_limit_usd_per_day: 10          # absent: no limit
instructions: ./gardener.md          # a path beside the file, or the text itself as a block
```

| Key                                    | When absent                                            |
| -------------------------------------- | ------------------------------------------------------ |
| `session.rotate.max_context_tokens`    | 250000, also when `rotate` gives only its other bounds |
| `session.compaction_window`            | `auto`: the harness compacts at its model's own limit  |
| `session.model`, `effort`, `harnesses` | As for a graph's session that leaves them out          |
| `event_time_limit`                     | `30m`                                                  |

```python
# hub/domain/sentinels/definition.py: engineering:definition-parser. The form, the file, and the CLI all end here.
def parse(doc: Mapping[str, object]) -> SentinelDefinition | list[DefinitionFault]:   # every fault, each with its path
    # session goes to SessionDecl's parser in hub/domain/graph/model.py unchanged, SESSION_KNOWN_KEYS included, so a key
    # added there is accepted here (engineering:session-settings-shared). An unknown key anywhere is a fault.

def render(d: SentinelDefinition) -> str:   # parse(render(d)) == d. Absent keys stay absent; instructions as a block
```

The CLI and the board read a referenced file and send its text in place of the path, as a graph's prompts are sent when
it is minted. A path outside the definition's folder is refused. A value that starts as a block on the line of a plain
`instructions:` key is the text itself. Text no block can hold is served quoted and tagged `!!str`, which means the
same.

## Domain

```python
@dataclass(frozen=True)
class Sentinel:
    sentinel_id: str                        # sen_<ulid>
    definition: SentinelDefinition          # the newest version
    version: int
    standing: Active | Paused               # Paused(cause "operator" | "spend-limit", by, at)
    # its person is the newest accountable fact, subject kind "sentinel", written when it is first defined

@dataclass(frozen=True)
class Seat:                                 # where one conversation may run at a time
    sentinel_id: str
    project_id: ProjectId | None            # null for lifetime_scope tenant
    @property
    def lease_name(self) -> str: ...        # "sentinel/<sentinel_id>" or "sentinel/<sentinel_id>/<project_id>"
```

| Act                                                                                                         | Gate                | Also needs                                                                                      |
| ----------------------------------------------------------------------------------------------------------- | ------------------- | ----------------------------------------------------------------------------------------------- |
| Define                                                                                                      | `sentinel:edit`     | `may_act_as` the identity                                                                       |
| Change the definition; correct the notes                                                                    | `sentinel:edit`     | `may_act_as` the identity, the old one and the new (`product:agent-access/edits-held-to-reach`) |
| A sentinel's own credential: write its seat's notes, send a report, read its seat's notes and conversations | `sentinel_itself()` | No verb, whatever its role. A gate this epic adds, for a conversation's token alone             |
| Pause, resume, wake, remove                                                                                 | `sentinel:edit`     |                                                                                                 |
| See a sentinel, its queue, and its reports                                                                  | `fleet:view`        | Held in the identity's whole area; else 404                                                     |
| Read its notes and conversations                                                                            | `transcript:read`   | The same                                                                                        |

`sentinel:edit` joins `Permission` and `TENANT_ONLY`; `admin` holds it as it holds every verb. A conversation, a report,
and the notes are each judged by an area of their own, so narrowing an identity never opens its past to more people. A
conversation's is the widest of the area of the notes it opened with and the identity's area at each event, widened in
the unit that offers the event; two different projects widen to the tenant. Its reports have the same area, and so have
the notes it saves. An operator's notes have the identity's area when they are written. A sentinel reads back only
conversations within its identity's present area.

A changed definition is a new version. A conversation keeps the version it opened with; notes and queue belong to the
seat and carry over. When `lifetime_scope` changes, the old seats' running conversations finish their event and end, and
no new seat is offered until they all have. Queued wakes move to the new seats in the order they were queued. Of the
interval wakes that would meet at one seat the oldest stays; on a change to `project`, an interval wake is dropped,
since it falls due again, and a by-hand wake with no project is queued at the seat of each project the identity can see.
A wake offered but not started when the scope changes stays with its conversation. If that ends without starting it, it
moves by the same rules; an interval wake still in hand at the seat is the one that stays. Until the old conversations
have ended, a runner is told a new seat is `held`. Their notes stay readable and are not merged.

Removing a sentinel ends its running conversation at once, drops its queue, and keeps its conversations and reports. A
sentinel counts as using its identity. It is handed over with the rest of its person's work.

## The first part

What `decision:sentinel-agents/first-part` serves, until the slices after it add the rest. Everything else in this spec
holds from the start.

| Part                      | Until it lands                                                                                                                          |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| Wakes                     | `garden.proposal.raised`, and by hand. Another kind, or `every`, is a fault at its place in `wake`                                      |
| `spend_limit_usd_per_day` | A fault, so that nobody relies on a limit nothing keeps                                                                                 |
| `lifetime_scope`          | Set when the sentinel is defined. A change is a fault that says to remove the sentinel and define it again                              |
| `session`                 | Taken whole. `rotate` has nothing to do, since the runner ends a conversation as `rotated` after each event and the next wake goes back |
| Harnesses                 | Claude Code alone has a sentinel launch, so a runner without it takes none                                                              |
| Notes                     | The conversation carries none and its first message has two parts, the instructions and the wake. A close names no revision             |
| Reports, the board's page | None. The operator reads conversations with the CLI, and stops a sentinel by pausing or removing it                                     |

A fault is one of the `definition-faults` that `PUT` answers. It comes from the hub and not from the parser, which reads
the whole form from the start.
