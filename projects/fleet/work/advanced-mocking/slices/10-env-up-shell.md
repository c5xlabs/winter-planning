---
name: env-up-shell
external: github:paul-gross/blizzard#2597
depends-on:
  - hub-offline-cutoff
  - forge-store
  - apply-engine
code:
  - blizzard-workspace/.winter/config/winter-service-process-compose/hub-host.sh::seed
  - blizzard-workspace/.winter/config/winter-service-process-compose/config.toml::service[name=hub]
  - blizzard-workspace/.winter/config/winter-service-process-compose/config.toml::service[name=forge]
  - blizzard-workspace/.winter/config.toml::env.feature.vars
---

# Apply the env shell on every `up` (operator)

Operator work: every change here is in the workspace repo, which no fleet worker edits, so it is filed as a
`blizzard:manual` issue. It is blocked by the three slices it builds on and blocks none. Builds the `hub-host.sh`
section of spec [System](../spec/starter-package.md#system) and the workspace rows of
[Workspace and harness changes](../spec/starter-package.md#workspace-and-harness-changes) other than
`hub-data-modes.md`, under `decision:advanced-mocking/env-shell-on-up`. In every feature env it delivers the four-hour
presence of `product:runner-presence`, the bare-env paragraph and the bring-up bullet of `product:starter-world`, and
the mock forge's part of `product:one-world`'s restart bullet.

## Change

- `hub-host.sh`, once the hub answers `/api/health`, applies `../blizzard-mock/fixtures/env/shell.yaml` with
  `--env "$WINTER_ENV"` and sets `runner_offline_after_seconds` to 14400 through `PATCH /api/admin/settings`. Each
  failure is logged and the hub keeps serving. It no longer writes `forge-records.yaml`, creates the `mock-forge`
  secret, or runs `config apply`.
- `.winter/config.toml` sets `BZ_FORGE_RUNTIME = "${BZ_WORKSPACE_DIR}/${WINTER_ENV}/.winter/state/forge"` in the feature
  band, beside `BZ_HUB_RUNTIME`.
- In `.winter/config/winter-service-process-compose/config.toml`, the hub service's comment says it applies the env
  shell, and the forge service's says its state is in `$BZ_FORGE_RUNTIME`.

## Acceptance

- A new, provisioned feature env's first `winter service up` leaves its hub holding the mock forge, its credential, and
  the `toy-api` and `toy-web` sources and repositories, linked to `default` with `toy-api` landing first; the loop walk
  of `blizzard:manual-hub` passes as written.
- A second `up` writes nothing. After a source is deleted through the product, the next `up` creates it again; a field
  edited through the product is left as edited and named in the hub service's log.
- After `up`, `GET /api/admin/settings` reads `runner_offline_after_seconds` as 14400.
- An issue filed on the mock forge is still there after `winter service restart <env>/forge`.
- With the forge down, `up` still brings the hub up serving, and its log names the failed apply.

## Out of scope

- `context/project/hub-data-modes.md`, which names `starter`: `reference-timings`.
