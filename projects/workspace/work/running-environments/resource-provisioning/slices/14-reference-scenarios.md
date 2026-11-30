---
name: reference-scenarios
external: github:paul-gross/winter#445
depends-on:
  - provision-commands
  - destroy-provision-phase
---

# Recorded scenarios of `provision`, `clean`, and provision teardown

Records `provision`, `clean`, and `ws destroy` with provision handlers against the reference tool and replays them
against the binary, proving [commands.md](../spec/commands.md), [plan.md](../spec/plan.md),
[execution.md](../spec/execution.md), [events.md](../spec/events.md), [preview.md](../spec/preview.md), and
[teardown.md](../spec/teardown.md) end to end under `decision:functional-parity`; each registered deviation carries its
`[deviation]` decision and expected result.

## Change

- Scenarios under `scenarios/provision/`, `scenarios/clean/`, and `scenarios/ws-destroy/`, recorded with
  `cargo dev record` from the reference tool, each over a fixture workspace whose `.winter/state.toml` records its
  environments and whose handlers run fixture scripts under the root that print their working directory and
  `WINTER_ENV`.
- No fixture declares a service or binds a provider, so no required-service check or service stop runs; a recording that
  still shows one is cut down until it does not.
- No production code changes.

## Acceptance

- `provision` scenarios: the full chain over one env; `--stage resource`; `--stage resource --seed`;
  `--name feature.<n>`; `--reset` with an explicit `reset`, with only `destroy`, and with neither; `--destroy` of a
  handler with no `destroy`; a failing apply that stops the later stages; each refusal of commands.md, Refusals; a glob
  matching nothing; `--dry-run`; `--json` of each.
- `clean` scenarios: handlers with and without `clean`; a failing clean that lets the next handler run; `--name` of a
  handler with no `clean`.
- `ws-destroy` scenarios: a data and a resource handler torn down before the worktrees go; a failing destroy without
  `--strict`; `--strict`; `--no-provision-teardown`; `--dry-run`.
- Deviation scenarios, each with its decision and `expected/`: an adopted extension declaring `[provision]` under
  `decision:workspace-provision-handlers`; a workspace-scope apply over two envs, and a workspace-scope destroy without
  `--name` and under `ws destroy`, under `decision:running-environments/resource-provisioning/shared-cleanup-policy`; a
  selected env with no directory beside one that exists under
  `decision:running-environments/resource-provisioning/missing-environment-outcome`; a failed first env followed by a
  second under `decision:running-environments/resource-provisioning/partial-run-reporting`; `--dry-run` of a reset with
  neither `reset` nor `destroy` under `decision:running-environments/resource-provisioning/preview-disclosure`; two
  unnamed handlers sharing a label under `decision:running-environments/resource-provisioning/handler-identification`; a
  malformed service token, `db`, on a data-stage handler of the first env, which the reference refuses after that env's
  dependency and resource stages ran and the binary refuses before any phase, under
  `decision:running-environments/resource-provisioning/required-service-validation`; a handler reading a feature band
  key with a stale `WINTER_PORT_BASE` in the caller's environment under
  `decision:running-environments/resource-provisioning/handler-environment`.
- `cargo dev gate full` exits 0.

## Out of scope

- The required-service check and the service stop against a real backend: the provider epics, each of which proves its
  own `up`, `status`, and `down`.
