# Resource provisioning engineering requirements

For `epic:running-environments/resource-provisioning`.

## What already holds

`engineering:external-code-boundary` and `engineering:process-execution` govern the user commands handlers run.
[provision-declarations.md](./spec/provision-declarations.md) holds the `[provision]` schema and how a handler starts.
`epic:running-environments/scope-environment` supplies runtime values, while
`epic:parallel-workspaces/environment-lifecycle` remains authoritative for environment identity and structural changes.
Required-service checks and the service stop of `ws destroy` call `epic:running-environments/service-orchestration`'s
dispatch ([provider-contract.md](../service-orchestration/spec/provider-contract.md)); stage execution itself starts no
service.

## Explicit execution plan (engineering:provision-plan-authority)

Selection, action composition, ordering, scope, and source attribution have one semantic definition shared by preview
and execution; validation never executes configured commands as a planning side effect. Skips and unresolved preflight
conditions are retained in the plan outcome. Serves `product:ordered-preparation`, `product:targeted-resource-actions`,
and `product:declared-cleanup-scope`.

## Recoverable aggregate outcomes (engineering:provision-failure-boundaries)

Execution preserves per-command, per-cwd, per-handler, and per-environment outcomes without treating external effects as
rolled back. Apply/destroy/reset short-circuit boundaries differ explicitly from best-effort clean; operational
exceptions cannot bypass the aggregate partial-result boundary. Serves `product:preparation-partial-results`.

## Separate service integration (engineering:provision-service-seam)

Required-service checking consumes service control and observation only for selected applicable handlers; it is not a
prerequisite for collecting or executing independent stages. Provision and service consumers use the same scope-value
policy once `decision:running-environments/resource-provisioning/handler-environment` is settled. Serves
`product:required-service-preconditions` and `product:ordered-preparation`.

## Destructive operation ownership (engineering:provision-effect-ownership)

Interrupted operations preserve enough outcome information to explain effects outside authoritative state. Structural
teardown retains resource failures even when continuing, and cannot infer provider cleanup success from an unverified
service stop. Serves `product:declared-cleanup-scope`, `product:resource-teardown-integration`,
`product:destroy-stops-services`, and `product:preparation-partial-results`.

## Teardown options of `ws destroy` (engineering:destroy-teardown-options)

This epic registers `--no-provision-teardown` and `--strict` on `ws destroy` and adds `Options.provision_teardown` and
`Options.strict` to [destroy.md](../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md), Domain,
as its System table assigns; its provision teardown phase reads both, and the `on_env_destroy` phase of
`epic:agent-ready-operation/executable-extensions` later reads `Options.strict`. The same change sets
`Forwarded.provision_teardown` and `Forwarded.strict` of
[teardown.md](../../../delivered/parallel-workspaces/nested-workspaces/spec/teardown.md), Forwarded, from those fields,
so each nested child's `ws destroy` receives the options, which nested-workspaces leaves to the options' owner. Serves
`product:resource-teardown-integration`, `product:destroy-stops-services`, and `product:nested-teardown-preservation`.

Acceptance:

- A `ws destroy --force --no-provision-teardown` of an env holding a nested child starts the child's
  `winter ws destroy <env>` with `--force` and `--no-provision-teardown`, and one without the option starts it without.
- A `ws destroy --force --strict` of an env holding a nested child starts the child's `winter ws destroy <env>` with
  `--force` and `--strict`, and one without `--strict` starts it without.
- With `--strict`, a failed provision teardown ends the target with `StrictAbort` naming the provision phase; a failed
  service stop is a warning and ends nothing.
