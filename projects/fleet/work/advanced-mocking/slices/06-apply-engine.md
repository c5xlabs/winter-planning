---
name: apply-engine
external: github:paul-gross/blizzard#2593
depends-on:
  - fixture-document
  - forge-seed-routes
code:
  - blizzard-mock/src/blizzard_mock/mock_data/cli.py::fixture_apply
  - blizzard-mock/src/blizzard_mock/mock_data/cli.py::fixture_list
  - blizzard-mock/src/blizzard_mock/mock_data/internal/runtime_config.py::resolve_db_url
  - blizzard-mock/src/blizzard_mock/fixture_workspace/service.py::FixtureWorkspaceService
---

# `fixture apply` and the shell's configuration

Builds the apply engine over the hub's and the forge's HTTP routes, with the shell's configuration records as its first
writer: steps 0, 3, 4, and 5 of spec [System](../spec/fixture-format.md#system), resolution in
[Keys and references](../spec/fixture-format.md#keys-and-references), the `X-Blizzard-Tenant` header of
[Tenants](../spec/fixture-format.md#tenants), `fixture apply` and `fixture check` of
[CLI](../spec/fixture-format.md#cli) but `--tenant`, [Report](../spec/fixture-format.md#report), the ledger's `done`
rows of [Data](../spec/fixture-format.md#data), and the tenant defaults and secrets of
[Flows](../spec/fixture-format.md#flows). It applies the env shell of spec [System](../spec/starter-package.md#system),
and lands the `mock.md` row and the `fixture list` parts of the `store-seeding.md` and `tools.md` rows of spec
[Workspace and harness changes](../spec/starter-package.md#workspace-and-harness-changes). It delivers
`engineering:env-only-targets` and `engineering:public-paths` for the shell's configuration records, and serves
`product:fixture-reconcile`, `product:fixture-files`, `product:fixture-targets`, and `product:realistic-content`. Until
their slices land, a fixture of any other kind, and a shell's `people` and `invitations`, are refused as not yet
applied, naming the kind or the field.

## Change

- `fixture apply` and `fixture check`, with `--env` and the other flags and exit codes of spec
  [CLI](../spec/fixture-format.md#cli) but `--tenant`, replace today's stubs, and `fixture list` is removed. The
  blizzard-mock README and the mock-data README stop calling the `fixture` group a stub and drop `fixture list`. `--env`
  resolves every target, and every `${NAME}`, from `winter env --resolve <name>`, and never falls back to
  `$DATABASE_URL`.
- Step 0 refuses, before any write, naming the target, and with no flag or variable to turn it off: a hub or forge
  address that is not the env's own loopback port, which it never contacts; a store outside the env's runtime
  directories; a hub that answers `GET /api/me` with `401`; and a hub whose answer lacks `hub_admin: true` or the target
  tenant's `config:edit`, `graph:edit`, or `chunk:control`.
- The engine calls each kind's module, its step-3 checks, step-4 plan, and writer, by kind, and the shell's is the
  first. A kind with no module yet is refused with exit 2 as not yet applied, not as invalid, since `fixture schema`
  already accepts it.
- The ledger at `$BZ_HUB_RUNTIME/fixtures/ledger.db` records every key an apply creates as a `done` row. A reference
  resolves against the same apply, then the ledger, then the env. A key the export, the forge, or the graph list holds
  but the ledger lacks is recorded, not created again; a ledger key whose record is gone is dropped and created again.
- Step 4 compares every key the env holds on every field the fixture declares, and reports each difference unreconciled,
  naming the field, without writing it. Nothing, the ledger included, is written until steps 0 to 4 pass for every file.
- The report, text or JSON, lists what was created, left unchanged, and left unreconciled, and the seconds taken. A
  write that fails after writes began exits 4, keeping what was written with its ledger rows.
- Every tenant call sends `X-Blizzard-Tenant` with the env's first tenant's id.
- The shell writer reads `GET /api/config/export?version=3`, creates absent secrets through the secret API, one per
  request, then sends the absent records and the adopted `default` project, `standard` urgency, and `settings` through
  `config apply`. It appends new urgencies to the tenant's live order. It sends `settings` only on an apply with no
  prefix whose fixture adopts the urgency `settings` names.
- A prefixed repository gets its own forge repository, created through `/_seed/repos` with one initial commit.
- An env-shaped test harness that every later slice's `blizzard-mock:e2e` checks reuse. It mints a scratch winter
  workspace through the fixture-workspace service, as the acceptance-loop e2e test does, with one feature env whose
  resolved `BZ_*` variables name a real hub from the sibling blizzard (`needs_blizzard`), the mock forge, and, where a
  check needs one, a runner the harness starts, so step 0 accepts it with no override.
- In `blizzard-context`, `verification/blizzard/commands/mock.md` widens `blizzard-mock:e2e` to cover the harness's
  checks, and `tooling/store-seeding.md` and `verification/blizzard/tools.md` drop `fixture list`, still naming
  `fixture apply` a stub until `starter` lands.

## Acceptance

- On an env whose hub already holds the env shell's slugs from the version-2 document, as today's `hub-host.sh` writes
  them, applying `fixtures/env/shell.yaml` records them, creates none of them again, and reports each field it declares
  differently; a second apply writes nothing (`blizzard-mock:e2e`).
- The env shell applies with the env's runner down and no runner store present, and opens neither store.
- A fixture written in a scratch directory applies as the env shell under `fixtures/` does.
- A shell declaring `default` and `standard` edits them on its first apply and compares them on the next. A prefixed
  shell declaring `settings` sends none, and reports `settings` unreconciled when it differs from the export.
- A shell with N secrets takes N secret-API requests, one per secret, and one `config apply`
  (`blizzard-mock:unit-test-scoped`).
- A source the env holds, declared with a different `locator`, is reported unreconciled naming `locator`, and nothing is
  written for it. An extended fixture creates only what was added, and nothing the fixture does not declare is removed.
- A hub or forge address that is not the env's own, the hosted hub among them, is refused naming the target, with no
  request sent to it. A store outside the env's runtime directories, a hub answering `401`, a missing permission, and an
  unresolved reference, refused at its file and line, each exit 2 before any write, the ledger included.
- A runners fixture, and a shell declaring `people`, are refused with exit 2 as not yet applied, naming the kind and the
  field.
- Once the hub holds two open tenants, an apply into the env's first tenant succeeds, with no `409 tenant_required`.
- The same shell applied with `--prefix p1-` and `--prefix p2-` gives two copies, each repository with its own forge
  repository.
- A `config apply` failure injected after the secrets are created exits 4; rerunning the same command finishes the apply
  and creates nothing twice.
- `fixture check` reports the same plan as `fixture apply` and leaves the env and the ledger unchanged.
- An apply opens connections only to the env's hub, forge, and stores (`blizzard-mock:unit-test-scoped`).
- `blizzard-context:reference-lint`, `blizzard-context:registry-drift`, and `blizzard-context:markdown-format` pass.

## Out of scope

- Store writes, the ledger's `pending` rows, and the shell's people and invitations: `shell-people`.
- Applying the env shell on every `up`: `env-up-shell`.
- `reset --env`: `reset-env`.
- `--tenant`, and applying into a tenant it creates: `tenant-flag`.
- Pointing agents at `fixture apply` in `tooling/store-seeding.md` and `verification/blizzard/tools.md`, and naming
  `starter` in the READMEs: `starter`, once every kind applies.
