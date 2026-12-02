# Provision events

The events of `provision` and `clean`, as `--json` writes them (shape C of
[output-formats.md](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md)) and as text.
[execution.md](./execution.md) and [preview.md](./preview.md) say when each is written; [teardown.md](./teardown.md)
says how `ws destroy` maps them. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of the
`winter-workspace` repository at `b57b020`; the reference's vocabulary is
`modules/provision/provision_reporter.py:195-357`. Message wording is the binary's own (`decision:functional-parity`).

## Domain

```rust
// crates/core/src/provision/events.rs — product:preparation-partial-results, engineering:provision-failure-boundaries
// Progress, results, and outcomes are events of their own; a handler's output is only ever an ExecutionOutputLine,
// and a diagnostic only ever stderr, so neither is read as a result
pub enum ProvisionEvent {
    Started { scope: String, stages: Vec<Stage>, action: Action, envs: Vec<String> },
    SubtargetStarted { stage: Stage },
    NoHandlers { stage: Stage },
    ServiceCheck { stage: Stage, required: Vec<ServiceToken>, outcome: Option<CheckOutcome> },  // None: skipped
    ExecutionStarted { label: String, action: Action, cwd: PathBuf },
    ExecutionOutputLine { label: String, line: String },
    ExecutionCompleted { label: String, action: Action, exit: i32 },
    ExecutionError { label: String, error: String },
    HandlerResult(HandlerOutcome),
    HandlerWarn { stage: Stage, scope: HandlerScope, label: String, name: Option<String>, notice: WarnKind },
    PlanHandler(PlannedLeg),
    Finished(PhaseOutcome),
}
pub enum WarnKind { Notice(Notice), ProjectMissing { project: String, path: PathBuf } }   // the latter: preview only
pub struct PlannedLeg {
    pub stage: Stage, pub scope: HandlerScope, pub label: String, pub name: Option<String>, pub action: Action,
    pub commands: Vec<String>, pub required_services: Vec<String>, pub service_check_preview: Option<String>,
    pub cwd: String, pub cwds: Vec<PathBuf>, pub shared: bool, pub project: Option<String>,
    pub unverified: Vec<Unverified>,
}
pub type ProvisionSink<'s> = dyn FnMut(&ProvisionEvent, &mut Diagnostics<'_>) -> Result<(), Termination> + 's;
pub fn json(event: &ProvisionEvent) -> serde_json::Value;
pub enum TextStream { Stdout, Stderr }
pub fn text(event: &ProvisionEvent, action: Action) -> Option<(TextStream, String)>;   // None: nothing written
```

`json` and `text` are the domain's, because `provision` and `clean` both write them; `ws destroy` maps the events to its
own (teardown.md).

## Interfaces

### Events and text

| Event                 | `--json` line                                                                                                                                                                               | Text                                                                                                              |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| `Started`             | `{"type":"started","env","subtargets","action","envs"}`                                                                                                                                     | `<Verb> '<env>': <subtargets joined ' → '>`; the Workspace phase adds `(shared by <envs joined ', '>; runs once)` |
| `SubtargetStarted`    | `{"type":"subtarget_started","subtarget"}`                                                                                                                                                  | a blank line, then `[<subtarget>]`                                                                                |
| `NoHandlers`          | `{"type":"no_handlers","subtarget"}`                                                                                                                                                        | `(no handlers declared for '<subtarget>')`                                                                        |
| `ServiceCheck`        | `{"type":"service_check","subtarget","status","required","satisfied","started","failure"}`                                                                                                  | Service check, below                                                                                              |
| `ExecutionStarted`    | `{"type":"execution_started","label","action","cwd"}`                                                                                                                                       | `[<action>] <label> (cwd=<cwd>)`                                                                                  |
| `ExecutionOutputLine` | `{"type":"execution_output_line","label","line"}`                                                                                                                                           | `<line>`                                                                                                          |
| `ExecutionCompleted`  | `{"type":"execution_completed","label","action","exit_status"}`                                                                                                                             | `✓ <label> → exit 0`; non-zero `✗ <label> → exit <n>`                                                             |
| `ExecutionError`      | `{"type":"execution_error","label","error"}`                                                                                                                                                | stderr `✗ <label> — error: <error>`                                                                               |
| `HandlerResult`       | `{"type":"handler_result","subtarget","scope","source","name","action","service_check","runs","exit_status"}`                                                                               | nothing: the run lines above carry it                                                                             |
| `HandlerWarn`         | `{"type":"handler_warn","subtarget","scope","source","name","notice","message"}`                                                                                                            | `! <label>[ <name>] — <message>`                                                                                  |
| `PlanHandler`         | `{"type":"plan_handler","would_run":true,"subtarget","scope","source","name","commands","action","required_services","service_check_preview","cwd","cwds","shared","project","unverified"}` | `would <action>: <label>[ <name>][ (project=<p>)] → <commands joined ' && '>[ [requires: <tokens>]] (cwd=<cwd>)`  |
| `Finished`            | `{"type":"finished","status","aborted_at","stop","not_attempted"}`                                                                                                                          | Finished, below                                                                                                   |

```text
values     env           the phase's scope: the env name, or "workspace" for the Workspace phase
           envs          the envs the phase serves: [<env>] for an Env phase; every selected env that exists for the
                         Workspace phase
           subtarget     "dependency" | "resource" | "data"
           scope         "workspace" | "feature-environment" | "feature-worktree"
           source        always "project"
           name          the handler's `name`, or null
           action        "apply" | "destroy" | "reset" | "clean"; on Started, the run's; elsewhere, the leg's
           runs          [{"cwd", "exit_status"}], one per working directory that ran, in order
           exit_status   handler_result: 0 when the handler is ok, else 1; execution_completed: the cwd's exit,
                         negative for a signal
           service_check service-check.md, Summary
           notice        "no_destroy" | "no_clean" | "reset_degraded" | "shared_skipped" | "project_missing"
           unverified    ["scope_environment"] or ["scope_environment", "service_state"]
           status        "ok" | "aborted" | "error"
           aborted_at    the stage when status is "aborted", else null
           stop          null, or {"kind": "precondition" | "interrupted" | "not_attempted", "message"}
           not_attempted [{"subtarget", "label", "name"}], the phase's acting legs that never started, in plan order
<Verb>     Provisioning (apply), Destroying, Resetting, Cleaning, as the run's action (provision_reporter.py:66-86)
streams    every text row on stdout unless it says stderr; a stderr row goes through diagnostics::notice
           (reconciliation.md, Events and text)
order      within a phase, events follow execution.md, Phases; every phase writes exactly one Started and, unless
           the sink stopped, one Finished, attempted or not
missing    a selected env with no directory, when another selected env exists, is one Started and one Finished after
           every other phase, its Finished {"status": "error", "aborted_at": null, "stop": {"kind": "precondition",
           "message": "environment <env> does not exist (expected <root>/<env>); run `winter ws init <env>`"},
           "not_attempted": [...]} (execution.md, Missing environments;
           decision:running-environments/resource-provisioning/missing-environment-outcome)
           text: its Started line, then stderr "Error." and "  precondition: <message>", as Finished below
```

### Service check

```text
# decision:running-environments/resource-provisioning/service-precondition-policy
# product:required-service-preconditions: satisfied, started, failed, and bypassed are told apart
status     "passed" | "failed" | "skipped" (--no-service-check: the bypass, so the outcome names it)
required   every token the stage requires, "<scope>/<service>"
satisfied  the tokens running before the check and then ready
started    [{"service": "<scope>/<service>", "provider": "docker" | "process-compose" | "tmux", "target"}]; each
           started service is left running, in every status
failure    null, or {"kind", "message", "services"}; kind "no_provider" | "dispatch" | "unknown" | "scope" |
           "start" | "not_ready" | "interrupted"; message says why
           services, each once, by kind:
             no_provider              every required token
             unknown                  the tokens no provider declares
             scope                    the required tokens of that scope
             start                    the failed target, then each not-made target
             not_ready                the unhealthy, not_running, and absent names; failed_status providers go in
                                      the message
             dispatch, interrupted    empty
text       passed   "  services ready: <required joined ', '>[; started <started joined ', '>, left running]"
           skipped  "  services not checked (--no-service-check): <required joined ', '>"
           failed   stderr "  ✗ services: <message>[; started <started joined ', '>, left running]"
```

### Finished

```text
text   ok        a blank line, then "Done."
       aborted   stderr: a blank line, then "Aborted at sub-target '<aborted_at>'."
       error     stderr: a blank line, then "Error."
       then, when stop is not null: stderr "  <kind>: <message>"; when not_attempted is not empty: stderr
       "  not attempted: <label>[ <name>] (<subtarget>), …"
```

## Data

The delivered contracts this changes, each passage going with the events above:

| Delivered spec                                                                                                          | Change                                                                                                                                                                                                                                    |
| ----------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [output-formats.md](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md)                 | NDJSON event vocabularies, `provision`, `clean`: `service_check` after `no_handlers`                                                                                                                                                      |
| [results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md) | Terminal NDJSON event: `finished` carries `stop` beside `status`                                                                                                                                                                          |
| [results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md) | Interrupts and prompts, the row of an interrupt outside the service paths: `provision` and `clean` are not aborted at once; the running command is waited for and the closing events written before the exit 1 (execution.md, Interrupts) |
| [runtime.md](../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md)                               | Interrupts and signals: `provision` and `clean` defer too, from the first phase until the last closing event, and read `pending()` while deferred, after each command, lookup, and service-check call (execution.md, Interrupts)          |

The two interrupt rows are `decision:running-environments/resource-provisioning/interrupt-closing-outcome`'s: the
reference ended at once, and the decision has the run close first.

Registered deviations, each a change of what `--json` reports against the reference's events:

- `decision:running-environments/resource-provisioning/service-precondition-policy`: the `service_check` event, which
  the reference has not; its check ran silently and raised on failure.
- `decision:running-environments/resource-provisioning/shared-cleanup-policy`: `envs` on `started`, `shared` on
  `plan_handler`, and the `shared_skipped` notice, so a shared effect is named before it runs and a skipped one is named
  at all.
- `decision:running-environments/resource-provisioning/partial-run-reporting`: `stop` and `not_attempted` on `finished`,
  and a `started`/`finished` pair for each phase not attempted.
- `decision:running-environments/resource-provisioning/handler-identification`: `name` on `handler_result`,
  `handler_warn`, and `plan_handler`, and `notice` on `handler_warn`, since the reference's label alone can name two
  handlers.
- `decision:running-environments/resource-provisioning/missing-environment-outcome`: a `started`/`finished` pair, `stop`
  kind `precondition`, for each selected environment with no directory, after every other phase, when another one
  exists.
- `decision:running-environments/resource-provisioning/interrupt-closing-outcome`: the closing `handler_result` and
  `finished` of an interrupted run, and a `started`/`finished` pair for each phase the interrupt left unattempted.
- `decision:running-environments/resource-provisioning/preview-disclosure`: `cwds`, `shared`, and `unverified` on
  `plan_handler` (preview.md).

reconciliation.md is
[../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md).
