---
name: down-action
external: github:paul-gross/winter#470
depends-on:
  - up-action
---

# `down` of a docker scope

Builds `down` of [lifecycle.md](../spec/lifecycle.md), Down, and the provider's part of its Destroy: a Whole target runs
`compose down`, which keeps every volume, and a Partial one stops and removes only the selected containers. `ws destroy`
reaches it through the dispatch's `Verb::Down` with the bare `<env>`, so it uses the same `compose_scope` as
`service down <env>`. Delivers the partial-shutdown, whole-shutdown, volume-retention, and destroy bullets of
`product:docker-targeted-lifecycle`, and the bound on partial shutdown and volume deletion of
`engineering:docker-resource-ownership`.

## Change

- `down(call, target, env)`: after the load, `Empty` is `Ok` with one note, nothing stopped; `NoPrefix`,
  `NoComposeFile`, or `ComposeFileMissing` is exit 1 with no call; `Partial([])` is `Ok` with one note naming the
  target.
- `Whole` runs `compose down`, also when the scope declares no service but has a file. `Partial(S…)` runs
  `compose stop S…` and, when it exited 0, `compose rm -f S…`; the project's network and every other container stay.
- The whole-stop and partial-stop rows of compose-calls.md, Calls: Env `compose` from the call's `env`, stdin inherited,
  `Group::Shared` with `call.interrupts`, each output line streamed to `call.diagnostics` and none to stdout; an
  interrupt pending after `stop` ends `down` with `interrupted`, and `rm` is not run.
- No call passes `-v`, `--volumes`, or `--rmi`. A non-zero exit is its code; nothing is retried or rolled back.

## Acceptance

- Unit tests over a recording program port: `alpha` records `compose … down` alone; `alpha/api` records `stop api` then
  `rm -f api`; `stop` exiting 1 is 1 with no `rm` recorded; a scope with a file and no declared service records `down`;
  `Empty` records no call.
- A unit test: the recorded `down` carries `COMPOSE_PROJECT_NAME`, stdin inherited, and `Group::Shared` with the call's
  interrupts, and the fake call's lines reach the diagnostics buffer only.
- A unit test: an interrupt noted while the fake `compose stop api` runs answers `interrupted`, and no `rm` is recorded.
- A unit test, from compose-calls.md, Compose environment, no WINTER_PORT_BASE: a Whole `down` whose launch environment
  holds `WINTER_ENV`, `WINTER_WORKSPACE_PORT_BASE`, and `WINTER_SERVICE_PREFIX` alone records `compose … down` with
  `COMPOSE_PROJECT_NAME` and no `WSD_PORT_*`; a fake call exiting 1, as compose does on a `${WSD_PORT_API:?}` form,
  answers 1 with nothing retried.
- A unit test: no argv any `down` records, Whole or Partial, holds `-v`, `--volumes`, or `--rmi`.
- `cargo dev gate slice` exits 0.

## Out of scope

- The service stop of `ws destroy` as a command, its warnings, and its failure handling:
  `epic:running-environments/resource-provisioning`.
