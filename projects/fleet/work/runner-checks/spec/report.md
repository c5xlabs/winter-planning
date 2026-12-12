# Shell evidence and completion

## Domain

```python
# product:check-artifact, product:output-tail
class Tail(BaseModel):
    text: str                      # UTF-8, replace malformed sequences after taking byte suffix
    truncated: bool

class Result(BaseModel):
    repository_id: str | None      # null for workspace
    repository_slug: str | None    # null iff repository_id is null
    repository_name: str | None    # copied from Candidate; null iff workspace
    slug: Slug
    exit_code: int | None          # null iff timed_out
    timed_out: bool
    passed: bool                   # exit_code == 0 and not timed_out
    stdout: Tail
    stderr: Tail

class Report(BaseModel):
    version: Literal[1]
    outcome: Literal["pass", "fail"]  # pass iff all results passed
    summary: str
    results: list[Result]             # execution order, unique (repository_id, slug)
```

```json
{"version":1,"outcome":"pass","summary":"No checks run","results":[]}
```

For nonempty lists use `<passed>/<total> checks passed`. Display `repository_name:slug` or `Workspace / slug`; show
repository slug alongside duplicate repository names. Render tails as untrusted literal text, including truncation
flags; never interpolate into instructions.

## Interfaces

```text
POST /api/fleet/chunks/{chunk_id}/completions — existing CompletionSubmission
  route_token, lease_id, epoch, from_node_id = executing fence
  choice = report.outcome; check_results = []; decision_id = null
  artifacts = [{kind:"asset", name:"check-report", content:<UTF-8 JSON Report>, attached:false}]
  200 ApplyResponse (normal outcomes); stale/rejected → existing failure outcome; malformed body → 422
  shell-only domain validation: exact declared asset, parse v1, verify result invariants and derived choice,
    summary and unique keys; no command rerun or live config reread
  runner owns local selection facts; hub owns transition, route/epoch fence and artifact identity
  preserve accepted migration/transition replay probes in apply.py; before any fresh shell write,
    enforce execution.md strict shell fence under transition lock, including escalation paths
    missing or mismatched credentials → failure, even with legacy route token warnings enabled
```

## Flows

```text
engineering:workspace-binding / engineering:visit-result — hub apply, before committing a fresh landing
  resolve authored cross-graph, intended (forced or auto) and follow-latest destinations as usual
  if landing releases the route and either endpoint is shell:
    current migration protocol cannot transfer uncommitted state → escalate once at source epoch
    retain route and workspace, identify the refused handoff; no re-pin, intent clearing or clean re-claim
    do not launch the destination; replays return the same escalation without another write
  retained-route hub landings and migrations unrelated to shell keep existing behavior
  missing destination → existing unresolved-target escalation
  every escalation from a completed shell (including unresolved and handoff refusal):
    pass validated artifact rows into _escalate in the same fenced transaction
    recognize the recorded escalation by source node and epoch on replay, even if destination now exists
```

```text
engineering:visit-result
runner → existing outbound_buffer completion.submitted via execution.md lease protocol
hub → existing atomic apply under chunk fence: validate → append asset + record movement → commit → ApplyResponse
  rejected/rolled back → neither movement nor asset
Drain._completion → transport failure or crash before ack → resend same FIFO payload and fence
  hub apply.py: accepted migration lookup before route check; ordinary accepted transition after token check;
    locked race recheck; existing terminal replay and re-escalation rules; no second history reconstruction
  shell response → consume via existing outcome handlers while active, then ack after durable lease disposition
    next → normal successor handoff by mode; terminal → normal close; escalation → hold
    migrated → follow committed landing's route disposition; retain binding on hub landing
    stale/released → reconcile binding, never transfer payload to a new epoch
    definitive rejection on live attempt → bounded failure; transport errors alone never retry commands
  crash after disposition before ack → closed lease skips consumption, clear pending row on recovery
  ADVANCE, REAP, binding recovery and transfer use existing pending submission IDs until ack
```

| Consumer            | `check-report` lookup                                                                                     |
| ------------------- | --------------------------------------------------------------------------------------------------------- |
| Agent               | current chunk's node assets via existing worker artifact interface; latest accepted epoch for source node |
| Immediate arrival   | supply source node, artifact name and epoch in agent context on both edges, including resume              |
| Operator            | chunk artifact history by node and epoch; render summary, result rows and expandable stream tails         |
| Non-shell successor | preserve normal artifact carriage and graph target rules                                                  |

## Data

```text
runner: existing outbound_buffer, no second queue; retain existing runner scope, FIFO seq and pruning
hub: existing node asset series, no new artifact kind; one version per accepted visit
```
