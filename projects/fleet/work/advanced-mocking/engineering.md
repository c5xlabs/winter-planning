# Advanced mocking engineering

Engineering requirements for `epic:advanced-mocking`.

## What already holds

- The mock-data CLI writes the real hub and runner daemons' stores directly, through schema reflection, and depends on
  nothing from blizzard: it reads the hub's `GLOBAL_TABLES` when blizzard is installed beside it, and its own copy
  otherwise. Every write is checked against the reflected schema first and lands in foreign-key order
  (`blizzard-mock/src/blizzard_mock/mock_data/internal/reflected_store.py`,
  `blizzard-mock/src/blizzard_mock/mock_data/domain/schema_contract.py`).
- A hub store reset keeps the hub's global tables whole (people, their identities and memberships, and the hub-wide
  settings among them) and each tenant's starting project and urgency; it deletes every other row, the packaged graphs
  included (`blizzard-mock/src/blizzard_mock/mock_data/domain/seeding.py`).
- The hub applies a configuration document idempotently (`blizzard hub config apply`), which the workspace's hub service
  already uses to declare the mock forge, its sources, and its repositories.
- The toy repositories' bare origins are created only by `blizzard-mock-fixture`, whose `reset` deletes the env's whole
  scratch directory and creates them again from their seed history; the mock forge serves those origins and keeps each
  repository it has opened cached (`blizzard-mock/src/blizzard_mock/fixture_workspace/`,
  `blizzard-mock/src/blizzard_mock/forge/internal/git_backend.py`).
- The mock forge holds its issues, pull requests, comments, labels, check runs, commit status histories, GitHub App
  installations and tokens, levers, request journal, and rate-limit ledger in memory, and has no bulk or create-by-key
  route (`blizzard-mock/src/blizzard_mock/forge/internal/`,
  [`research/mock-composition/findings.md`](./research/mock-composition/findings.md)).
- The hub's runner offline cutoff is the constant `STALE_AFTER`, five minutes
  (`blizzard/src/blizzard/hub/domain/runners/registration.py`). The hub's settings registry declares each hub-wide
  setting once, and a setting of pass lifetime is changed through `PATCH /api/admin/settings` without a restart
  (`blizzard/src/blizzard/hub/config_keys.py`, `blizzard/src/blizzard/hub/api/admin_settings.py`).

## Bulk apply (engineering:bulk-apply)

An apply's cost grows with the tables and services it touches and with its rows only in whole batches, never one round
trip per row, so a script building a hundred thousand chunks finishes in minutes. Secrets, graphs, and hub-authored work
items are the exception: the hub creates each through its own route, one per request, and a world grows by chunks and
issues, not by them. Times are measured on the reference machine, `amd-9950x-fedora`, the Ryzen 9950X desktop. Serves
`product:fixture-scale`, `product:fixture-reconcile`. How the batches are made is in
[`spec/fixture-format.md`](./spec/fixture-format.md).

Acceptance:

- The round trips an apply makes to one table or one service grow at most as the number of its rows divided by a fixed
  batch size, plus a constant; a graph, a secret, and a hub-authored work item, each posted alone, count as one round
  trip of their own.
- A world of 100,000 chunks, each tied to a forge issue, applies to a sqlite store in under ten minutes on the reference
  machine.
- Rerunning that apply on the same env, which writes nothing, finishes in under one minute on the reference machine.
- A script applying a 100-chunk fixture 1,000 times with distinct prefixes reaches the same 100,000 chunks in under
  fifteen minutes on the reference machine, so what each apply costs before it writes a row is bounded too.

## Feature envs only (engineering:env-only-targets)

An apply writes only to a feature env's own stores and mocks, and contacts no other service.

Acceptance:

- An apply whose hub, forge, or stores are not the env's own, the hosted hub among them, is refused before anything is
  written, naming the target.
- No flag or variable turns the refusal off.

## The product's own write paths first (engineering:public-paths)

A record the hub can be told to create, in the state the fixture declares (its timestamps and lifecycle included),
through its own API or configuration document is created that way, so the hub enforces its own rules on it; the stores
are written directly only for records with no such path.

Acceptance:

- Projects, sources, repositories, forges, credentials, secrets, urgencies, tenant settings, scopes, routines, cadences,
  graphs, and hub-authored work items reach the hub through its API or `config apply`.
- Each record an apply writes directly to a store is listed, with the reason it has no public path, in the spec.

## The offline cutoff is a setting (engineering:offline-cutoff-setting)

The hub's runner offline cutoff is one hub-wide setting of pass lifetime, defaulting to today's five minutes, and every
path that derives a runner's or a host's online state reads it, so a feature env's hub can raise it to four hours
(`decision:advanced-mocking/offline-cutoff-setting`). The hub does not check it against the runner's tick, as no daemon
checks its side of a shared setting against the other's (`product:config/runtime/independent-daemon-settings`). Serves
`product:runner-presence`.

Acceptance:

- Left unset, a runner last heard from 4 min 59 s ago reads online and one heard from 5 min 1 s ago reads offline.
- Set to four hours, a runner and a host last heard from 3 h 59 min ago read online on the board and in the runner and
  host lists, and their next report is not taken as a reconnect; at 4 h 1 min they read offline on all of them, and
  their next report is taken as one.
- A change made through `PATCH /api/admin/settings` takes effect on the next pass, with no restart.
- A `blizzard-mock-data reset` leaves the setting as it was.
