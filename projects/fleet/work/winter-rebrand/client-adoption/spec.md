# Client adoption specification

For `epic:winter-rebrand/client-adoption`.

## System

```text
operator shell / automation → winter hub    → existing hub URL + saved session + tenant
host operator              → winter runner → selected host.sock or explicit runner URL
worker / lifecycle hook    → winter runner → injected runner URL + lease authority
either installed role      → context       → embedded catalog (epic:cli-context)
```

`product:stable-agent-commands`, `engineering:role-selection`: the selection unit is one role in one caller's
environment. `decision:winter-rebrand/client-first` permits local staging against the existing daemons.

| Input          | Resolution                                                                                                                                                                                                                                                                                                                      |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Local build    | `scripts/fleet-cli-package <role>` stages a native debug build in a fresh cache for a matching launcher target. For another target use the matching staged component from `epic:fleet-cli-release`.                                                                                                                             |
| Cache entry    | Under the caller's cache home, `winter/versions/<role>/<version>/<target>/` holds `winter-<role>` and `component.toml`. Verify the staged archive checksum, then complete its handoff and executable fields with role, version and target as in `tests/fleet-cli/handoff.py`'s local package. Never overwrite a released entry. |
| Selection      | Nearest inherited `.winterrc` value for `versions.<role>`, else the user's `winter/config.toml` default. Cache presence does not select a build. No release-source override.                                                                                                                                                    |
| Effective call | In the actual cwd, with the service user's PATH, home and allowed XDG settings, `winter <role> --version` must report `winter-<role> <version>`. Check the staged binary digest too.                                                                                                                                            |
| Reversal       | Before activation restore only that role's prior selection. After activation apply the [issued-work checks](#data) in reverse. Never retry a failed call through the previous client.                                                                                                                                           |

Compare the launcher's selected target with the compiler host triple before staging. Never relabel a native build to
satisfy a different target. A mismatch, including GNU versus musl Linux, requires a matching staged archive; if
unavailable, postpone that host without changing its selection.

## Domain

`product:automation-hold`, `engineering:writer-hold`: add a local writer hold to the Blizzard hub build that ships the
new producers, before changing package names. That build and every later hub build, including `winter-hubd`, must pass
the same hold probe.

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

## Interfaces

`product:worker-entry`: resolve the launcher in the runner's `AllowlistedEnv` for spawn, judge, resume and
non-interactive hooks. Use `worker.path_prepend` for its directory. Stage in the effective cache. Use a worker account
without access to operator sessions; pass only allowlisted settings and per-invocation identity.

Provision the launcher and selected runner component in that same environment for local and CI journey workers and
mock-driven crash tests. Use the staged role from the tested revision. Probe from the worker's directory before spawn,
without an absolute test-only launcher path or an ask-command override.

| Producer                                             | Consumer                                                                                                                                                               |
| ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `runner/harness/harness_shared.py`                   | `BLIZZARD_RUNNER_ASK_CMD` defaults to `winter runner ask`; inspect explicit overrides separately. Retain the [worker identity](../service-runtime/spec.md#interfaces). |
| `runner/harness/worker_hooks.py` and harness bundles | `winter runner heartbeat` and `winter runner session-end` inherit the lease and trace parent. No token in argv, output or diagnostics.                                 |
| Preamble, workspace prompts, hook instructions       | Only worker verbs for a lease. `winter runner context` and `winter hub context` resolve locally under `decision:winter-rebrand/context-entry`.                         |
| Host harness processes                               | OpenCode `drive` and `attend` use the [local tooling](../service-runtime/spec.md#system), even on a host with no Python client on the worker PATH.                     |

For every installed binding, record the effective settings path, ownership, mode, digest and previous bundle selection.
On the stopped host, back up runner-owned files. Reuse the binding's `scaffold_runtime` renderers from the new wheel
with private staging writes and final runtime paths for embedded references. In particular, the OpenCode 1 config must
point at the installed plugin after staging is removed. OpenCode 2 has no generated files. Atomically replace only
verified generated files. Recompose bundled settings through the existing host startup path. Never run whole-host
`init`, edit immutable snapshots or overwrite custom settings. Stop on drift or collision; restore saved files and prior
selections as a set. Inspect actual `--settings` paths and plugin loads for both bundled and unbundled invocations.

`product:python-client-deprecation`, `engineering:python-client-freeze`: the `tests/fleet-cli/<role>.json` ledger state
classifies each key; the Winter replacement is the same key under `winter <role>`.

| Ledger state  | Python registration   | Rust `commands.json` | Deprecation mark | Freeze                         | Parity                          |
| ------------- | --------------------- | -------------------- | ---------------- | ------------------------------ | ------------------------------- |
| `implemented` | required, live client | required             | required         | `frozen` digest                | `check_leaf` and compare cases  |
| `excluded`    | local maintenance     | absent               | refused          | none, moves in service-runtime | refusal probe                   |
| `rust-only`   | absent                | required             | n/a              | n/a                            | Rust tests; no Python reference |

```python
# Mark source: click's own flag on every implemented leaf; alias spellings share its command object.
@chunk_group.command("get", cls=FleetCommand, deprecated="Use `winter hub chunk get`.")
# Before the callback, one stderr line; stdout and exit status unchanged. An existing hand-written warning follows it.
#   DeprecationWarning: The command 'get' is deprecated. Use `winter hub chunk get`.
# contracts/cli/<role>.json records "deprecated": true and click's "(DEPRECATED: ...)" help label.

# tests/fleet-cli/inventory.py reconcile(), from the deprecating change on
assert set(registrations) == {k for k, v in saved.items() if v["state"] != "rust-only"}
assert {k for k, v in saved.items() if v["state"] in ("implemented", "rust-only")} == set(catalog)
assert bool(cmd.deprecated) == (row["state"] == "implemented")
assert row["frozen"] == digest(contract_node(role, key))  # implemented only; written once by the deprecating change
# The 205 / 60 implemented counts stay fixed. check_leaf drops row.get("rust_options", []) from the Rust side before
# comparing; group listings add non-hidden rust-only keys. A new Rust command is a rust-only row, never a Python one.
# A Rust behaviour change on an implemented command moves its compare case into the Rust tests.

# compare.py and refusals.py, Python reference only: strip exactly that notice line before any stderr check.
```

```text
changes/unreleased/deprecate-python-<role>-client.md, one per role
  kind: deprecated   surfaces: [cli]   removes-in: the minor after the release that carries it
  body: a | Deprecated | Replacement | table, one row per implemented key and alias spelling,
        `blizzard <role> <key>` → `winter <role> <key>`
```

## Flows

```text
tests/fleet-cli: independent fixture per (hub, runner) = (Python, Python), (Rust, Python),
                                                      (Python, Rust), (Rust, Rust)
  setup   Python saves an authenticated operator login; worker has a separate home with no login
  hub     reuse saved session → chunk ingest with explicit project and tenant → chunk id → chunk promote → chunk get
  worker  work-items <chunk-id> → ask → question id; hook reports session exit
  hub     question answer → runner resumes the waiting session
  worker  chunk asks → artifact create --name <declared-output> (stdin) → artifact staged
  hooks   heartbeat during work; session-end on exit → runner completes step → published output
  hub     chunk get → same work, one answer, one published output
```

Compare argv, stdin, stdout, stderr, exit status, request principal and stored effects against the Python case. Missing
selection or rejected authority stops ordinary calls. On uncertain submission, read the holder before deciding; never
replay automatically. Hooks keep their best-effort exit contract: check receipt separately; `session-end` skips
elicitation. If the launcher, selection or component is missing, the generated hook or plugin emits a sanitized warning
on stderr and returns success without retrying. Record missing receipt as a failed adoption check even when the worker
succeeds. An ordinary `ask` still fails. A refused lease never selects an operator route.

The fleet operator performs the live activation by hand under `decision:winter-rebrand/manual-activation`, writing
`request.json` directly; the outline below is the intended order, not a scripted procedure.

```text
live activation, only after the isolated four-pairing proof
  record prior pauses and producer versions; stop external issuance and pause all runners at hub and host
  wait for racing claims, active sessions, takeovers and submissions across every project to settle
  timeout or unknown outcome → postpone without killing workers; reconcile, restore only temporary controls
  stop drained hosts; wait for outstanding hub turns; deploy the Blizzard build with hold requested at boot
  require its acknowledgement → refresh files → start hosts paused → check selections and effective hooks
  recheck issued work and transitions → publish bindings → release hold and restore previous availability
```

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
