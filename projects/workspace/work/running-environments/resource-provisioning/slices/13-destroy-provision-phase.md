---
name: destroy-provision-phase
external: github:paul-gross/winter#444
depends-on:
  - teardown-run
  - destroy-service-stop
  - epic:parallel-workspaces/nested-workspaces
code:
  - winter-workspace/crates/core/src/env_destroy.rs::Options
  - winter-workspace/crates/core/src/env_destroy.rs::destroy
  - winter-workspace/crates/core/src/commands/ws/destroy.rs::REGISTRATION
  - winter-workspace/crates/core/src/termination.rs::RepoMessage
  - winter-workspace/crates/core/src/bootstrap.rs::Action
---

# Provision teardown in `ws destroy`, with `--strict` and `--no-provision-teardown`

Adds steps 5 and 7 of [destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md), Per
target, and its Provision teardown section: `provision::teardown` called before the service stop, or its plan under
`--dry-run`, each `ProvisionEvent` mapped to an `InitEvent`, and a failed stage kept as `ProvisionTeardown`. It
registers the two options `engineering:destroy-teardown-options` assigns this epic, adds `Options.provision_teardown`
and `Options.strict` as destroy.md, System, gives, and sets `Forwarded.provision_teardown` and `Forwarded.strict` of
[teardown.md](../../../../delivered/parallel-workspaces/nested-workspaces/spec/teardown.md), Forwarded, which
`epic:parallel-workspaces/nested-workspaces` lands. Delivers `product:resource-teardown-integration`,
`engineering:destroy-teardown-options`, the `--no-provision-teardown` and `--strict` bullets of
`product:destroy-stops-services`, and the forwarding of both options for `product:nested-teardown-preservation`, under
`decision:running-environments/resource-provisioning/shared-cleanup-policy`, a registered deviation.

## Change

- `commands/ws/destroy.rs` registers `--strict` and `--no-provision-teardown` from the `ws destroy` row of
  [command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md), Commands,
  and sets `Options.strict` and `Options.provision_teardown`; its test that refuses both as unknown arguments is
  replaced.
- Before calling `provision::teardown`, `env_destroy::destroy` reads the registry with `state_registry::read`, as
  destroy.md, Provision teardown, registry, gives: an `Err` is one `ProvisionTeardown` `Config` per stage and a
  provision teardown failure, and under `--dry-run` one warning with no plan written.
- `env_destroy::destroy` hands its `dispatch` and that registry to `provision::teardown` and calls it at step 7 unless
  `provision_teardown` is false, after the children of step 6 and before the service stop of step 8; under `--dry-run`
  it calls it with `dry_run` at step 5, after the child preview and before `WouldRemoveWorktree`, unless
  `provision_teardown` is false.
- `Forwarded.provision_teardown` and `Forwarded.strict` are set from `Options`, so each nested child's
  `winter ws destroy <env>` gets `--no-provision-teardown` and `--strict` exactly when the parent did.
- `termination.rs`'s `RepoMessage` gains `StrictAbort`, `ProvisionTeardown`, `StrictPhase` with `ProvisionTeardown`
  alone, `Hook` being `epic:agent-ready-operation/executable-extensions`'s to add with its phase, and `ProvisionCause`
  with `Config` and `Status`, rendered as destroy.md, Domain, gives.
- `bootstrap.rs`'s `Action` gains the actions of destroy.md, Provision teardown, events: `provision_teardown_started`
  with `data → resource`, `provision_subtarget_started`, `provision_no_handlers`, `provision_handler_done`,
  `provision_handler_warn`, `would_provision_teardown`, and `provision_teardown_finished`, each with the text
  `[<repo>] <action> <detail>`, trimmed; command events map to `CmdStarted`, `CmdOutputLine`, and `CmdCompleted`, and an
  execution error to `RepoError` with the label.
- Not under `--dry-run`: each stage whose end is `Config` or `Status` is its own `RepoError` `ProvisionTeardown`; both
  stages run whatever the first ended, as the reference runs both and then checks strict. Once `teardown` returns with
  any such failure, `--strict` writes one `StrictAbort(ProvisionTeardown)`, the target fails, and nothing after step 7
  runs; without it the failure is remembered, the target fails at the end, and teardown goes on. Under `--dry-run` the
  `StageEnd`s are ignored and `provision_teardown_finished` is `ok`.
- No record of a successful provision is read or written.
- `crates/core/topics/ws/destroy.md` says that data then resource handlers' `destroy` run before services stop,
  workspace-scope handlers never run, `--no-provision-teardown` skips them but not the stop, and `--strict` keeps the
  env when provision teardown fails.

## Acceptance

- Component tests through the re-exported `env_destroy::destroy`, handed a `DispatchPorts` whose `providers` hold the
  test's own `ServiceProvider` and the index `declared_index` builds over it, since an `InProcess` run cannot reach a
  test provider: with `force` and a data and a resource handler it runs data's `destroy`, then resource's, then the
  provider's `down`, then removes the worktrees, writing the `provision_*` actions in order.
- A component test the same way: a failing data `destroy` without `strict` still runs resource's, calls `down`, removes
  the worktrees, writes `ProvisionTeardown` with `failed with status 'error'`, and ends the target with success false;
  with `strict` resource's `destroy` still runs, data's `ProvisionTeardown` is written, then one `StrictAbort` naming
  provision teardown, and it calls no `down`, removes nothing, and keeps the env and its index.
- A component test the same way, with a provider whose `down` fails: `strict` ends with a warning and the target
  succeeds.
- A component test the same way: `provision_teardown` false runs no handler and still calls `down`.
- Component tests through `InProcess`: `ws destroy --force alpha` with a data and a resource handler and no provider
  runs both `destroy`s before the worktrees go; `--no-provision-teardown` runs neither; `--strict` and
  `--no-provision-teardown` parse.
- A component test through `InProcess`: `--dry-run` writes `would_provision_teardown` per handler with
  `<action>: <commands>`, runs no command, and `provision_teardown_finished` is `ok`; with `--no-provision-teardown` it
  writes none.
- A component test: a workspace-scope resource handler with `destroy` never runs and writes `provision_handler_warn`.
- Component tests of forwarding over an env holding a nested child: `--force --no-provision-teardown` starts the child's
  `winter ws destroy <env>` with `--force` and `--no-provision-teardown`, and one without it starts it without;
  `--force --strict` forwards `--strict`, and one without does not.
- A component test: a registry that cannot be read at step 7 gives one `ProvisionTeardown` `config error: …` for data
  and one for resource, runs no handler, and fails the target; with `--strict` it is `StrictAbort`; under `--dry-run` it
  is one warning and the preview still succeeds (destroy.md, Provision teardown, registry).
- A component test: a malformed `[provision]` gives `ProvisionTeardown` with `config error: …` for each stage and the
  destroy goes on.
- `cargo dev gate slice` exits 0.

## Out of scope

- The `on_env_destroy` hooks of step 9, which also read `Options.strict`:
  `epic:agent-ready-operation/executable-extensions`.
