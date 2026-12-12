# Graph authoring and admission

## Domain

```yaml
# product:runner-modes, product:check-routing — nodes excerpt
nodes:
  verify:
    executor: runner
    mode: shell
    checks: [build, test]
    checks_timeout: 600
    judgement:
      choices:
        pass: {description: All selected checks passed., to: review}
        fail: {description: At least one check failed., to: build}
    retries: {max: 2, exhausted: escalate}
```

| `NodeDoc` field                   | Runner, absent mode or `agent` | `shell`                                                    |
| --------------------------------- | ------------------------------ | ---------------------------------------------------------- |
| checks                            | existing inline commands       | required list of Slug, `[]` valid                          |
| checks_timeout                    | existing validation            | optional positive integer seconds; reject booleans         |
| judgement                         | existing rules                 | worker, exactly `pass` and `fail`, ordinary choice targets |
| produces                          | existing declarations          | implicit single node asset `check-report`                  |
| prompt, session, checks_cwd       | existing rules                 | forbidden                                                  |
| judgement prompt, requires_checks | existing rules                 | forbidden                                                  |
| action, with, run, polling        | existing runner rules          | forbidden                                                  |

```text
YAML loader → NodeDoc.mode: Literal["agent","shell"] | None (absent only)
  reject unknown/explicit null mode and any explicit mode on executor: hub
  preserve authored field presence through file inlining and validation; reject explicit shell produces
  NodeCheck: collect node+field errors; reuse target, retries, graph reachability and reserved-name checks
  reject arrival prompt additions targeting shell and session references to shell; no prompt file lookup for shell
  Reification._node → Node.mode; normalize runner omission to agent, hub to None
  shell: prompt=judgement_prompt=session_source=None; session=resume (unused), judged_by=worker
  Validator._check_artifacts includes implicit shell outputs before reification:
    any shell + graph-scoped check-report → graph validation error, including an unused graph artifact
    distinct shell nodes may each emit the node-scoped series
  synthesize produces=[{name:check-report,kind:asset}]; forbid duplicate declaration on this node
  serialize normalized graph back to authoring form without synthetic fields; preserve [] vs absent
```

`engineering:mode-compatibility`: omit default mode in canonical comparison and legacy definition output. Shell mode
participates in graph identity. Persist `graph_nodes.mode` as nullable String (NULL for old rows, agent or hub; `shell`
otherwise), checks as JSON including `[]`. No rewriting pinned YAML. Refuse downgrade with shell rows.

## Interfaces

```text
GraphNodeView, NodeConfig: mode?: "agent" | "shell" (absent means legacy); hub omits
NodeEnvelope for shell: prompt=null, judgement_prompt=null, no session plan; checks carry names only
Graph inspection and board: label shell separately, show names and pass/fail edges, no prompt/session controls
RunnerRegistrationRequest.shell_checks: bool = false
QueuePeekRequest.shell_checks: bool = false
RouteClaim.shell_checks: bool = false
QueuePeekEntry.shell_node: bool = false
```

| Admission point             | Predicate added to existing project, capacity, version and workspace checks            |
| --------------------------- | -------------------------------------------------------------------------------------- |
| Registration                | persist last advertised bit in runner registration; missing resets false               |
| Peek (including legacy GET) | graph contains shell ⇒ registration and request both opt in                            |
| Next-claim explanation      | use registered bit; report incapable if missing                                        |
| POST `/api/fleet/routes`    | under claim lock repeat graph check with claim bit; existing 409 incapable denial      |
| Held route / recovery       | verify registered support before shell envelope emission; refuse incompatible recovery |

```text
EligibilityCheck: any shell in pinned graph requires shell support even at an agent entry.
  traverse through shell and hub; only reachable agent nodes contribute required lineages
  apply existing _lineage_satisfied to every such lineage, even for shell entry
  empty capability list valid only for opted-in shell work with no reachable agent
  retain DFS stop rules at escalation, migration and terminal; repeat admission on destination claim
runner claim/fill: advertise support only for providers implementing check execution
  peek even without available model quota; select shell_node without subscription
  permanent agent incompatibility → pass over before claim; temporary quota loss after claim →
    hold route and wait under existing subscription policy at agent entry; no shell subscription
```

Retain the opt-in on the winning route (boolean default false on hub route storage). Require it and current registration
for every shell envelope, including `next_envelope`, rekey and GET recovery. On downgrade, reject incompatible
held-route recovery before returning executable data; do not release dirty work automatically. Use additive wire fields,
declared problems and regenerated fixtures/clients throughout.

## Mint boundary

```text
decision:runner-checks/activation
  shared validation before mint, default installation and reconciliation:
    incomplete capability → node-scoped "shell mode unavailable"; never reinterpret as agent
    complete capability → ordinary mode validation above; mint independent of current runner availability
  no runtime override; removing the temporary rejection leaves all wire and route checks in force
```
