---
name: settings-reference
code:
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/blizzard/hub/domain/config/repositories.py::RepositoryFields
  - blizzard/src/blizzard/hub/domain/config/forges.py::ForgeFields
  - blizzard/src/blizzard/hub/domain/config/work_sources.py::WorkSourceFields
  - blizzard/tests/guards/test_operator_docs.py::test_the_scan_covers_the_deployment_pages
external: github:paul-gross/blizzard#2757
---

# Settings reference

Publishes the one resolution order and the list of every tuning knob, with a guard that holds the list to the code, so
each later slice adds its knobs to a list that already exists and is checked ([resolution.md](../spec/resolution.md)).
Delivers `product:one-resolution-order`, the list of `product:constant-inventory`, and the account home of
`engineering:knob-account`.

## Change

- `docs/deployment/settings-resolution.md` states the order ([resolution.md](../spec/resolution.md) §Domain) and holds
  the knob list (§The knob list): a row for every `pass` and `session` key live today, for every tuning field the
  repository, forge, and work-source records already have, and for every tuning node key graphs already write; §Pairs;
  and the inventory's "Left in code" list.
- §Pairs holds the hub's and the runner's `transcripts.record_max_bytes`, and each one's entry states that the hub's
  must be at least the runner's and links to the other (`engineering:cross-daemon-accounts`).
- `docs/deployment/graph-node-keys.md` gives an entry for each tuning node key a graph author writes today
  (`bounce_cap`, `poll_interval`, `poll_timeout`, `retries.max`, `checks_timeout`).
- `hub-settings.md`, `runner-settings.md`, `graph-node-keys.md`, and each record's deployment page link the new page.
- `tests/guards/test_operator_docs.py` gains the knob list checks of [resolution.md](../spec/resolution.md) §The knob
  list, each with an offender test as the file's link checks have. Its `UNDOCUMENTED` set starts as every live key with
  no entry today; `hub-settings-accounts` and `host-settings-accounts` empty it.

## Acceptance

- The guard passes on the published pages: `blizzard:docs-references`.
- The guard reports as offenders: a live key with no row; a live key outside `UNDOCUMENTED` with no entry; a `NodeDoc`
  or record field neither listed nor classified; a row naming a key its declarer lacks; a row whose default differs from
  the declared one; and a pair whose entries do not link each other: `blizzard:docs-references`.
- The pages are formatted: `blizzard:markdown-format`.
