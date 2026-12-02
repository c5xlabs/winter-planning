---
name: provision-events
external: github:paul-gross/winter#435
depends-on:
  - plan-build
---

# The provision events and their rendering

Adds `ProvisionEvent` of [events.md](../spec/events.md), Domain, every variant but `ServiceCheck`, with `WarnKind`,
`PlannedLeg`, `ProvisionSink`, `json`, `text`, and `TextStream`, and the outcome records the events carry:
`PhaseOutcome`, `Status`, `Stop`, `Precondition`, `NotAttempted`, `StepRef`, `HandlerOutcome`, and `CwdRun` of
[execution.md](../spec/execution.md), Domain, and `Unverified` of [preview.md](../spec/preview.md), Domain. It carries
the change events.md, Data, makes to
[results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md),
Terminal NDJSON event: `finished` carries `stop` beside `status`. Delivers the structured-outcome bullet of
`product:preparation-partial-results` and the outcome record of `engineering:provision-failure-boundaries`, under
`decision:running-environments/resource-provisioning/partial-run-reporting`,
`decision:running-environments/resource-provisioning/handler-identification`,
`decision:running-environments/resource-provisioning/shared-cleanup-policy`,
`decision:running-environments/resource-provisioning/missing-environment-outcome`, and
`decision:running-environments/resource-provisioning/preview-disclosure`, each a registered deviation of what `--json`
reports.

## Change

- `provision/events.rs` holds the events, the sink type, and `json` and `text`, which render each event as the table of
  events.md, Events and text, gives it, with the values and `<Verb>` rows below it and Finished's text.
- `provision/execute.rs` holds the outcome records, with `HandlerOutcome::ok`; `provision/preview.rs` holds
  `Unverified`.
- A handler's output is only ever `ExecutionOutputLine`; a stderr row goes through `diagnostics::notice`.
- Nothing writes the events until `handler-launch`, so they and every type they carry are `pub` and re-exported by name
  from `lib.rs` for their tests, as destroy.md's Visibility paragraph gives for its entries: `json` as `provision_json`,
  `text` as `provision_text`, `TextStream` as `ProvisionTextStream`, and `Stop` as `ProvisionStop`, since lib.rs already
  exports bootstrap's `text` and `TextStream` and restack's `Stop`; `ProvisionEvent`, `WarnKind`, `PlannedLeg`,
  `ProvisionSink`, `Status`, `PhaseOutcome`, `StepRef`, `Precondition`, `NotAttempted`, `HandlerOutcome`, `CwdRun`, and
  `Unverified` by their own names.
- The re-export is permanent. Every type the re-exported items' signatures name is `pub` with them, with the fields it
  exposes, and is re-exported here or by the earlier slice that adds it.

## Acceptance

- Unit tests of `json`, one per variant: the `type` and every key the table lists; `source` is always `"project"`;
  `name` is null for an unnamed handler; `handler_result`'s `exit_status` is 0 for an ok handler and 1 otherwise, and
  `execution_completed`'s is the exit, negative for a signal; `envs` of a Workspace phase's `started` lists every env it
  serves; `notice` takes each of its five values; `unverified` renders `["scope_environment", "service_state"]`.
- Unit tests of `finished`: `stop` is null or `{"kind", "message"}` with kind `precondition`, `interrupted`, or
  `not_attempted`; `not_attempted` lists `{"subtarget", "label", "name"}` in plan order; `aborted_at` is the stage only
  when status is `aborted`.
- Unit tests of `text`: `Started` of the Workspace phase adds `(shared by alpha, beta; runs once)`; `<Verb>` follows the
  run's action; `ExecutionError` and every Finished row but `ok` go to stderr; Finished with a stop and unattempted legs
  writes the `<kind>: <message>` and `not attempted:` lines; `HandlerResult` writes nothing; `HandlerWarn` writes
  `! <label> <name> — <message>`.
- Unit tests of `HandlerOutcome::ok`: false with an error, false with one run exiting 1, true when every run exits 0.
- `cargo dev gate slice` exits 0.

## Out of scope

- `ServiceCheck` and its rendering, and `service_check` after `no_handlers` in output-formats.md's vocabulary:
  `required-service-check`.
- `ws destroy`'s mapping of these events to `InitEvent`s: `destroy-provision-phase`.
