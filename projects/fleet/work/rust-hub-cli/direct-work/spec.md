# Steer a live chunk and answer waiting agents

## Interfaces

`product:direct-work-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved
bearer for that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`.
With no selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body
unless a command specifies a projection or document format. Warnings go to stderr.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub question answer "$QUESTION_ID" "Keep the current branch" --tenant "$TENANT" --json
```

### `winter hub chunk pause`

Pause CHUNK — hold it where it stands until resumed. A runner holding the chunk parks its worker after a brief grace
period, keeping the claim; an unclaimed chunk is held out of the queue. Refused when the chunk is done, stopped, or
delivering.

```text
winter hub chunk pause CHUNK_ID [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/chunks/{chunk_id}/pause`. Success: 202 · object including `chunk_id`, `current_node_id`,
`graph_id`, `project_id`, `runner_id`, `workspace_id`, `status`, `work_refs`, `awaiting_external_merge`.

### `winter hub chunk resume`

Resume a paused CHUNK — clear the pause. A held chunk continues from its current node; an unclaimed one rejoins the
queue. Resuming an unpaused chunk changes nothing; refused only when the chunk is unknown.

```text
winter hub chunk resume CHUNK_ID [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/chunks/{chunk_id}/resume`. Success: 202 · object including `chunk_id`, `current_node_id`,
`graph_id`, `project_id`, `runner_id`, `workspace_id`, `status`, `work_refs`, `awaiting_external_merge`.

### `winter hub chunk detach`

Forcibly release CHUNK from its runner. The runner's claim is removed and the chunk stays at its current node; its
status re-derives from its remaining facts, ready only when nothing else holds it. Refused when nothing holds the chunk
— a stopped or done chunk is held by nothing.

```text
winter hub chunk detach CHUNK_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `POST /api/chunks/{chunk_id}/detach`. Success: 202 · object including `chunk_id`, `current_node_id`,
`graph_id`, `project_id`, `runner_id`, `workspace_id`, `status`, `work_refs`, `awaiting_external_merge`.

### `winter hub chunk requeue`

Close CHUNK's open escalation and requeue it at its current node. CHUNK returns to the queue. At a graph-declared human
gate it waits on a decision instead, opening one if the visit holds none; a resolved one sends CHUNK to the queue.
Refused when CHUNK has no open escalation.

```text
winter hub chunk requeue CHUNK_ID [--note NOTE] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--note`: A note binding every later session on the chunk, as an answer does.

**HTTP:** `POST /api/chunks/{chunk_id}/requeues`. Success: 202 · object including `chunk_id`, `current_node_id`,
`graph_id`, `project_id`, `runner_id`, `workspace_id`, `status`, `work_refs`, `awaiting_external_merge`.

### `winter hub chunk restart`

Force CHUNK onto a node now, on a freshly minted session. The move has happened when the command returns: the running
worker is stopped and the chunk re-enters at the node, where `migrate` only takes effect at the next transition. Refused
when CHUNK is done or stopped, the node is not on the graph, or `--to-graph` names CHUNK's own graph or a retired one.

```text
winter hub chunk restart CHUNK_ID [--to-graph TO_GRAPH] [--node NODE] [--by ACTOR] [--note NOTE] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--to-graph`: Move CHUNK onto this graph as part of the same move — a graph id, or a name resolved to the newest
  enabled mint of it. Omit to restart CHUNK where it stands; naming its own pin is refused.
- `--node`: Node name to force CHUNK onto, on --to-graph's graph when one is given and CHUNK's own otherwise. Omit for
  its current node's name, or that graph's entry node if CHUNK has never moved.
- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)
- `--note`: A note binding every later session on the chunk, as an answer does.

**HTTP:** `POST /api/chunks/{chunk_id}/restart`. Success: 202 · object including `chunk_id`, `current_node_id`,
`graph_id`, `project_id`, `runner_id`, `workspace_id`, `status`, `work_refs`, `awaiting_external_merge`.

**Result:** Submit `node`, `to_graph` and any `note`. Report the landed node only after the Hub confirms the new
session.

### `winter hub chunk stop`

Terminally abandon CHUNK — the operator's last-resort verb. CHUNK becomes `stopped` and is never offered to a runner
again; its runner is released and any open escalation closed. Refused when CHUNK is already done or stopped. There is no
`un-stop`.

```text
winter hub chunk stop CHUNK_ID [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/chunks/{chunk_id}/stop`. Success: 202 · object including `chunk_id`, `current_node_id`, `graph_id`,
`project_id`, `runner_id`, `workspace_id`, `status`, `work_refs`, `awaiting_external_merge`.

### `winter hub chunk done`

Mark CHUNK done from any status, including `stopped`. Its runner is released, it leaves the delivery lines it waits in,
and its work items become eligible for closure. Completing a done chunk changes nothing.

```text
winter hub chunk done CHUNK_ID [--by ACTOR] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/chunks/{chunk_id}/complete`. Success: 202 · object including `chunk_id`, `current_node_id`,
`graph_id`, `project_id`, `runner_id`, `workspace_id`, `status`, `work_refs`, `awaiting_external_merge`.

### `winter hub chunk migrate`

Set, overwrite, or clear CHUNK's standing migration intent. `--node` present selects `forced`, absent selects `auto`;
`--cancel` clears a standing intent and conflicts with `--to-graph`/`--node`. The intent is consulted at the chunk's
next transition.

```text
winter hub chunk migrate CHUNK_ID [--to-graph TO_GRAPH] [--node NODE] [--cancel] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--to-graph`: Migration target — a graph id or name. Required unless --cancel.
- `--node`: Force landing on this node name on the target graph (forced mode). Omit for auto (name-matched).
- `--cancel`: Clear the chunk's standing migration intent.

**HTTP:** `PATCH /api/chunks/{chunk_id}`. Success: 202 · object with `chunk_id`, `default_effort`, `default_harnesses`,
`default_model`, `environments_wanted`, `graph_id`, `intended_migration`, `project_id`, `project_name`, `project_slug`,
`urgency`.

**Result:** Send `intended_migration: {to_graph, node?}` or `intended_migration: null` for `--cancel`. No immediate
restart.

### `winter hub decision list`

List open decisions awaiting a human (gate surfacing), or only one project's.

```text
winter hub decision list [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/decisions`. Success: 200 · object with `decisions`.

### `winter hub decision resolve`

Resolve an open decision by picking CHOICE; the chunk then moves on along that choice. Only the first resolution counts:
a later one is refused and told who already resolved. Refused too when CHOICE is not one of the decision's choices, or
the decision was closed undecided by a restart or by its chunk ending.

```text
winter hub decision resolve DECISION_ID CHOICE [--by ACTOR] [--note NOTE] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)
- `--note`: A note binding every later session on the chunk, as an answer does.

**HTTP:** `POST /api/decisions/{decision_id}/resolutions`. Success: 200 · object with `choice`, `decision_id`, `note`,
`overrode_red_checks`, `resolved_at`, `resolved_by`.

**Result:** Send `choice` and an optional `note`. Report the recorded choice and actor. An already-decided gate names
the prior resolver and fails.

### `winter hub question answer`

Answer an open question; the waiting chunk's runner then resumes its session. Only the first answer counts: a later one
is refused and told who already answered. Refused too when the question's chunk has ended.

```text
winter hub question answer QUESTION_ID ANSWER_TEXT [--by ACTOR] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/questions/{question_id}/answers`. Success: 201 · object with `answer`, `answered_at`,
`answered_by`, `question_id`, `won`.

**Result:** Send only `{"answer":"ANSWER_TEXT"}`. If somebody already answered, identify that person and fail without
overwriting the answer.

### `winter hub question list`

Every open (unanswered) question across the fleet, or only one project's.

```text
winter hub question list [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/questions`. Success: 200 · array of records including `chunk_id`, `harness_id`, `node_id`,
`project_id`, `question_id`, `runner_id`, `session_id`, `answer`, `answered`.

## Flows

- Pause, resume, stop and done send `{}`. Detach is bodyless. Requeue is bodyless unless a note was supplied, then sends
  `{"note":"NOTE"}`. Restart includes both `node` and `to_graph` even when null.
- Migration requires a graph unless cancelling. Cancel rejects both graph and node (exit 2).
- Send `project` as a query filter on question and decision lists. Keep the bare question array and the decision object.
  A duplicate answer reports `answered_by` and the stored answer; a duplicate resolution reports `already_resolved_by`.
- Question rows show `ID  (chunk CHUNK): QUESTION` and optional `[A|B]`. Answer confirmation quotes the answer and says
  the runner will resume the session. Decision confirmation appends `— overrode red checks` when `overrode_red_checks`
  is true.
- Restart reports `current_node_name`, falling back to the requested node then `its current node`. Migration reports
  clearing, forced target node or automatic name matching; an absent returned intent on set reports
  `migration intent
  not set` rather than promising a transition.

Questions and gates are different waits. Answer the question ID with text or resolve the decision ID with one advertised
choice. A second resolution cannot replace the first. `--by` is accepted for compatibility but does not grant authority.
Requeue, restart and migration are never automatic fallbacks for one another.
