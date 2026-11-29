---
name: hosted-runners
external: github:paul-gross/blizzard#2483
depends-on:
  - host-scope-pilot
  - host-settings
  - host-records
  - host-hub-tokens
code:
  - blizzard/src/blizzard/runner/composition.py::HostRunnerReconcile
  - blizzard/src/blizzard/runner/host_pass.py::host_pass_stepper
  - blizzard/src/blizzard/runner/composition.py::build_hosted_runner_service
  - blizzard/src/blizzard/runner/composition.py::running_host_runner_service
  - blizzard/src/blizzard/runner/composition.py::_admission_of
  - blizzard/src/blizzard/runner/composition.py::build_runner_admission
  - blizzard/src/blizzard/runner/hosting/service.py::HostedRunnerService
  - blizzard/src/blizzard/runner/host_seeding.py::StoreHostedRunners
  - blizzard/src/blizzard/runner/host_seeding.py::HostedRunnerSeeder
  - blizzard/src/blizzard/runner/host_seeding.py::_import_token
  - blizzard/src/blizzard/runner/host_seeding.py::_seed_runner
---

# Hosted runner registrations

Moves the hosted-runners row in spec [Mixed ownership](../spec/migration.md#area-ownership), using the runner flows in
[Scope ownership](../spec/scopes.md#flows). Delivers `engineering:area-wiring` and `engineering:one-instance-per-port`
under `decision:adopt-di/after-runtime-config`.

## Change

- Register `HostRunnerReconcile` and `HostedRunnerService` for the running host at host lifetime, with the running
  host's admission (`running_host_runner_service` reaches `build_runner_admission` through `_admission_of`), and fill
  the `app.state.hosted_runners` and `start_failures` slots from them; the host runners routes migrate in
  `runner-api-host`, where they iterate `ServedRunners`.
- Register `host_pass_stepper` over the registered settings in force, the records reconcile and the runner reconcile.
- Move `StoreHostedRunners` out of the CLI module into the hosting area, reading through the host's engine instead of
  opening one per call. It and the seeder live in the area's edge module `runner/host_seeding.py`, outside the
  `runner/hosting/` package, whose layer may not import the edge types they take.
- The per-runner seed runs on every reconcile, not only at boot: `StoreHostedRunners.built` calls `_seed_entries` for
  each runner it starts. Move `_seed_entries`, `_import_token` and `_seed_runner` into the hosting area as a
  host-lifetime seeder with no `click` dependency. It resolves the registered `HostSettingsReader` and `HubTokens`, and
  the runner settings-store factory, which it takes as a legacy leaf that `runner-stores` adopts.
- The seeder builds its seed-time `RunnerSettingsReader` per seed, over the registered `HostSettingsReader`, as
  `_seed_runner` does today ([Objects built from settings](../spec/scopes.md#objects-built-from-settings)); the runner
  child's own reader is `runner-identity-harnesses`'. A refusal the seed raises as `click.ClickException` today becomes
  a typed seed refusal that `StoreHostedRunners` turns into the same `HaltedRunner` message.
- The seed loop (`seed_host`, `seed_hosted_runners`, `hosted_entries`, `seed_runners`) stays in the runner CLI and calls
  the same seeder, built over the engine it opens through a bounded compatibility entrypoint. Its callers migrate with
  their commands: the stopped-host calls in `tick` (`seed_runners`), `add` and `retire` (`seed_hosted_runners`) in
  `cli-runner-dual-mode`, and the `host` boot's in `cli-runner-host`.
- Keep the stopped-host `HostedRunnerService` that `runner add` and `retire` use, and its admission, on a bounded
  compatibility entrypoint until their commands migrate.

## Acceptance

- `blizzard:component-test`: adding a runner on a running host starts it at the next tick; retiring one drains it while
  its sibling keeps serving; a failed start is retried; a runner the hub retired is drained.
- `blizzard:component-test`: a reconcile that seeds a runner with a bad settings entry, or whose token cannot be opened
  because the host's key cannot be read, halts it with today's message; one whose stored token row no key opens still
  starts, with today's warning. The seed constructs no `HostSettingsReader` or `HubTokens` of its own.
- `blizzard:unit-test` (a layering guard in `tests/guards`): the hosting area, its edge module included, imports no
  `click` or `runner.cli` module; `blizzard:component-test`: the host tick opens no engine of its own.
- `blizzard:component-test` (`tests/component/runner/cli`): `runner add` and `retire` on a stopped host, and
  `runner host` boot seeding, behave unchanged.
- `blizzard:typecheck` and `blizzard:unit-test` (the host graph/identity guards in `tests/guards`) pass.
