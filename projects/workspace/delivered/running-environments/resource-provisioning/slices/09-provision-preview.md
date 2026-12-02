---
name: provision-preview
external: github:paul-gross/winter#440
depends-on:
  - required-service-check
---

# Previewing a plan

Adds `preview::run` of [preview.md](../spec/preview.md): the plan rendered as events with every check that needs no
command, lookup, or service call. It applies the boundaries of [execution.md](../spec/execution.md), Failure boundaries,
the pure `identity` of
[scope-identity.md](../../../../delivered/running-environments/scope-environment/spec/scope-identity.md) at each phase's
first acting leg, and steps 1 and 2 of [service-check.md](../spec/service-check.md), Check, `services::active` over
`DispatchPorts.providers` and their `declared`, which `required-service-check` lands; it writes one `PlanHandler` per
leg. Delivers the preview, shared-effect, and sandbox-disclaimer bullets of `product:declared-cleanup-scope` and the
preview half of `engineering:provision-plan-authority`, under
`decision:running-environments/resource-provisioning/preview-disclosure` and
`decision:running-environments/resource-provisioning/service-precondition-policy`, each a registered deviation.

## Change

- `provision/preview.rs` gains `run`, taking the invocation's `dispatch: &DispatchPorts<'_>` as execute::run does and
  reading it only for `services::active` and `declared`, answering `Executed::Completed` or `Stopped`, never
  `Interrupted`; nothing calls it until `provision-commands`, so it is `pub` and re-exported by name from `lib.rs` as
  `preview_provision`, since lib.rs already exports a `run`, for its tests, as destroy.md's Visibility paragraph gives
  for its entries.
- Per phase: `Started`; `EnvMissing` as the run; per stage `SubtargetStarted` and `NoHandlers`; for a stage whose
  `required` is not empty under `CheckMode::Run`, the providers and catalog steps alone, through `services::active` and
  one `declared_index` call with `ReadDeclared::Always` per such stage, `NoProvider`, a `collision()`, or `Unknown`
  failing the stage with a `ServiceCheck` of status `failed`, and no `status`, `up`, or poll.
- Per step: its notice as `HandlerWarn` wherever the run writes it; `identity` at the phase's first acting leg,
  `UnknownScope` or an index fault being `Precondition::Scope`; then `PlanHandler` with the fields of preview.md's
  table, `cwds` every resolved directory, `shared` true for a workspace-scope handler, `unverified` holding
  `scope_environment` always and `service_state` when the handler requires services, and `service_check_preview`.
- A missing `<root>/<env>/<project>` writes `HandlerWarn` `ProjectMissing`, and under apply, destroy, and reset also
  stops the phase with `ProjectWorktreeMissing`.
- Missing environments follow execution.md, Missing environments.
- `preview::run` writes no disclaimer line and no event for one: preview.md, Flows, text, gives the line to the command
  files, which `provision-commands` lands.
- Preview starts no program, runs no lookup, calls no provider action but `declared`, and writes no file.
- The re-export is permanent. Every type the re-exported items' signatures name is `pub` with them, with the fields it
  exposes, and is re-exported here or by the earlier slice that adds it.

## Acceptance

- Unit tests with a recording program port and a recording file port: a full chain over two envs with a workspace-scope
  handler starts no program, writes no file, and gives the Workspace phase's `plan_handler` `shared` true and the
  `<root> (workspace root, shared by: alpha, beta)` cwd.
- Unit tests of `plan_handler`: a feature-worktree handler lists one `cwds` entry per project repository; a reset with
  only `destroy` gives two events, destroy then apply; a handler requiring `alpha/db` gives `service_check_preview`
  `alpha/db` and `unverified` with `service_state`; under `--no-service-check` it is `skipped`.
- Unit tests of warnings: destroy of a handler without `destroy` writes `no_destroy`; reset of one with neither `reset`
  nor `destroy` writes `reset_degraded`.
- Unit tests of failures, each ending `finished` with status `error` or `aborted` as the run would: an unrecorded env is
  `precondition`; a required service no active provider declares fails its stage with `service_check` status `failed`
  and no `status` or `up` call; a missing project worktree under apply is `precondition`.
- A unit test: a test provider records only `declared` calls.
- `cargo dev gate slice` exits 0.
