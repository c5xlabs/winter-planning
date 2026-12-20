# Automation hold specification

For `epic:winter-rebrand/automation-hold`.

## Domain

`product:automation-hold`, `engineering:writer-hold`: add a local writer hold to a Blizzard hub build, before changing
package names. That build and every later hub build, including `winter-hubd`, must pass the same hold probe.

```text
hub config  hold.directory   string, boot-time; declared in hub/config_keys.py; absent = unconfigured installation
<hold.directory>/request.json  {"generation": int, "mode": "hold" | "run"}  deployment owner as hub user, atomic rename, 0600
<hold.directory>/status.json   {"generation", "mode", "process", "state", "outstanding": {passes, turns, operations}}
                                hub-written; outstanding.operations = [{"id", "target"}], the writer journal below
running → hold requested → draining → held → run requested → recovering → running
```

The configured hub reads the request before boot reconciliation and monitors it during service. Missing, corrupt or
regressing control state on a managed installation blocks automation. Unconfigured installations retain normal startup.
Acknowledge the current generation and process only after closing admission and draining every active pass, turn and
outbound operation. Process-local counts alone cannot establish a clean drain.

Persist the accepted generation, requested mode and drain status alongside the request, outside the recovery set. Before
admitting a writer, durably mark its pass or turn outstanding with an operation id and target. Clear it only after
recording the outcome. On restart, an interrupted drain, incomplete release or unresolved operation blocks
acknowledgement, deferred recovery and release, even with zero running tasks. Compare the journal with hub records and
the actual forge result. Require the operator to record the disposition, including how an already applied effect is
reflected locally, before continuing. Unknown outcomes stay blocked. Never resubmit to discover the result.

| Writer                               | While held                                                                                                                                                          |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Sweep.all` and manual pass routes   | Suppress boot and timed passes, reject explicit steps. Retain each original timed or stepped mode.                                                                  |
| Delivery                             | Defer actionless escalation, `recover_turns`, driver ticks, wakes and new turn submission. Do not interrupt active tasks.                                           |
| External ingest and forge automation | Stop upstream jobs and restrict mutation access at ingress. Allow operator reads and binding edits, pause controls, host reports and completion of existing leases. |

Serialize admission and hold changes in the hub. On explicit release run deferred boot reconciliation once before
starting the driver and restoring prior sweep modes. Require a higher generation for a mode change. A repeated request
at the same generation and mode is a status read. Restore upstream jobs only after checking binding access. Runner
pauses independently govern claims and resumes.

## Data

`engineering:instruction-inventory`, `product:outstanding-assignments`: read-only inventory, keyed by owner and
reference. Record location, command path and verb, role, host, graph id, chunk or recurring source id, state and
disposition. Exclude argument values and credential-bearing URLs.

| Reference         | Resolution                                                                                                                                                                                                                                                                  |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Editable producer | Scan packaged `hub/graphs`, `blizzard-infra/graphs` including shared prompts, installed `.blizzard/context`, workspace instructions, `blizzard-usage`, operator scripts and generated hooks. Inspect argv arrays and rendered commands. Classify live, local or historical. |
| Issued work       | Join every nonterminal chunk to its pinned graph via `graph get`, including paused and held routes. Follow prompt and nested graph references independently of the current default. Include retained session instructions.                                                  |
| Future work       | Resolve defaults, routine pins, cadences and standing migrations to the graph each would select. Missing access or opaque instructions mean unresolved.                                                                                                                     |
| Disposition       | New producers use newly minted definitions. Finish old work with compatibility available, or explicitly repin eligible unmoved work with `chunk set --graph` once. For held work require an operator decision on migration.                                                 |

Before a same-name mint, evaluate each pinned graph under `docs/deployment/chunk-operations/migration.md`:

```text
explicit intended_migration → takes precedence even when its auto match misses
otherwise pinned mint override → true | false | inherit hub follow_latest
effective true → newest enabled newer mint at transition; same destination name or fallback to entry
```

Include held work and fallback landings. Defer publication on unresolved or unapproved exposure. Recheck policy,
eligible hosts and bindings immediately before publishing with competing changes suspended. Re-read after a lost reply.
Repin only an unclaimed first-node chunk; a matching target is complete. Preserve prior attempts and evidence.

To reverse after activation, suspend new issuance, check the prior producer versions against the same inventory, then
restore prompts, defaults, scripts and the harness build generating the hooks for future calls. Keep both executables
reachable, including a working Winter selection in every affected caller environment, through the last queued
assignment, pending transition and resumed session that needs them. Restore a previously absent selection only after
that check. Unresolved references block withdrawal in either direction.
