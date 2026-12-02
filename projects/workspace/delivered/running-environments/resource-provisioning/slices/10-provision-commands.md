---
name: provision-commands
external: github:paul-gross/winter#441
depends-on:
  - handler-declarations
  - provision-preview
  - epic:parallel-workspaces/environment-lifecycle
---

# The `provision` and `clean` commands

Adds `provision PATTERNS...` and `clean PATTERNS...` of [commands.md](../spec/commands.md): the domain entry
`provision::run` with `ProvisionError` and `Provisioned`, the two command files that differ only in the `Request` they
build, the refusals, the selection, and the order of Running, steps 1 to 9, with the interrupt deferred from the first
phase until the last closing event. Their rows are the `provision` and `clean` rows of
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md), Commands and
Combination rules, and their output shape C of
[output-formats.md](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md). Literal names
pass `env_name::check` of `epic:parallel-workspaces/environment-lifecycle`. Delivers the stage and resource-plus-data
bullet of `product:ordered-preparation`, the selection, combination, and refusal bullets of
`product:targeted-resource-actions`, the no-prompt bullet of `product:declared-cleanup-scope`, and the missing-target
bullet of `product:preparation-partial-results`, under
`decision:running-environments/resource-provisioning/missing-environment-outcome`,
`decision:running-environments/resource-provisioning/shared-cleanup-policy`,
`decision:running-environments/resource-provisioning/interrupt-closing-outcome`, and
`decision:parallel-workspaces/environment-lifecycle/env-name-grammar`, each a registered deviation.

## Change

- `provision::run` takes `host: &dyn ProviderHost` and `interrupts: &Interrupts` beside its `ports`, as commands.md,
  Domain, gives; the command files pass `cx.host` and `cx.interrupts`, and `run` defers that `interrupts`.
- `crates/core/src/commands/provision.rs` and `commands/clean.rs` register the options of commands.md, Options, make the
  refusals of Refusals before the domain call in the order given, build the `Request`, choose the sink's JSON or text
  form, and map `ProvisionError` and `Provisioned` to their `Termination`s as commands.md, Domain, gives.
- `provision.rs` gains `run`: one `services::builtin()` call, whose list is `DispatchPorts.providers` of the
  `DispatchPorts` built from `run`'s `ports`, `host`, `interrupts`, and `env`, the loaded `Workspace`, and that list,
  handed to `preview::run` or `execute::run` (commands.md, Running, step 8); the load, the registry read, Selection, the
  missing-environment check of step 4, the `[provision]` parse after it, the selector, `plan::build` with `Shared::Run`,
  then `preview::run` under `--dry-run` or `execute::run`, inside `Interrupts::defer` of
  [runtime.md](../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md) for a real run only.
- Under `--dry-run` with text output, once `preview::run` answers `Completed`, the command file writes the disclaimer
  line of [preview.md](../spec/preview.md), Flows, text, on stdout (commands.md, Running, step 8); `--json` writes none.
- Selection follows commands.md, Selection: literals deduplicated and sorted by code point, then glob matches of the
  environments present; only globs matching nothing is `NoMatch` with `No environments matched: <patterns>` on stdout,
  also under `--json`, exit 0.
- When every selected env is missing, `ProvisionCommandError::EnvMissing` names the first, before the parse or any
  event; otherwise the missing ones go to `Plan.missing` and the run exits 1.
- No action prompts, under `--json` or not, interactive or not.
- The exit is 0 when every phase ended `Ok` and nothing is missing, 1 (`Termination::Reported`) otherwise, the sink's
  ending for a stopped run, and `Termination::Aborted { interrupted: true }`, exit 1, for an interrupted one.
- `context/architecture/changes.md`, A domain module, gains how the command files map `provision::run`'s failure and
  answer; A command gains that `provision` and `clean` defer the interrupt from the first phase until the last closing
  event, not only around one child, and read `pending()` while deferred, after each command, lookup, and service-check
  call, under `decision:running-environments/resource-provisioning/interrupt-closing-outcome` and the runtime.md and
  results-and-exit-codes.md rows of [events.md](../spec/events.md), Data; as with every deferral, a pending interrupt
  still ends the invocation.
- `crates/core/topics/provision.md` and `crates/core/topics/clean.md`, referenced from `root`: the stages and their
  order, the three scopes and their working directories, `--stage`, `--seed`, `--name SCOPE.NAME`, `--reset`, and
  `--destroy`; that workspace-scope handlers run once before any env and their destroy, reset, and clean run only under
  `--name workspace.<name>`; the required-service check, that it starts only the named services and leaves them running,
  and `--no-service-check`; `--dry-run`; that each command is a fresh `sh -c` with the caller's permissions; and, for
  `clean`, that it runs only declared `clean` commands and is not `ws clean`.

## Acceptance

- Component tests through `InProcess`: `provision alpha` over a three-stage `[provision]` runs dependency, resource,
  then data and exits 0; `provision alpha --stage resource --seed` runs resource then data apply; `clean alpha` runs
  only the declared `clean` commands.
- Component tests of refusals, each exit 1 with no command run and its message of commands.md, Domain, on stderr:
  `--reset --destroy`, `--seed` without `--stage resource`, `--stage resource --seed --reset`,
  `--stage resource --seed --name feature.x`, `--destroy` with neither `--stage` nor `--name`, a pattern with `/`, and
  `provision Alpha!` with a name the rule refuses.
- Component tests of selection: `provision beta alpha alpha` runs `alpha` then `beta`, once each; `provision 'zz*'`
  matching nothing writes the no-match line and exits 0, also with a malformed `[provision]`.
- Component tests of missing environments: `provision typo` exits 1 with the `winter ws init typo` hint and no event,
  also with a malformed `[provision]`; `provision alpha typo` runs `alpha`, then writes `typo`'s pair, and exits 1.
- Component tests: a malformed `[provision]` exits 1 with the `ProvisionEntry` error; a malformed service token exits 1
  before any phase.
- A component test: `provision alpha beta --destroy --stage resource` runs no workspace-scope `destroy` and writes one
  `shared_skipped` warning per such handler, with stdin closed and no prompt.
- A component test: `--dry-run --json` writes `plan_handler` events, runs no command, and exits 1 for a required service
  no provider declares.
- A component test: `provision alpha --dry-run` text output ends with the disclaimer line; `--dry-run --json` holds no
  such line.
- A component test with an interrupt already pending (`interrupt_pending`): no command starts, each phase's `finished`
  lists its acting legs under `not_attempted`, the closing events are written, and the invocation exits 1 with the
  aborted notice; that a running command is waited for is `run-interrupts`'s test.
- A component test: a stdout that cannot be written ends as results-and-exit-codes.md, A stdout that cannot be written,
  gives.
- `cargo dev gate slice` exits 0.
