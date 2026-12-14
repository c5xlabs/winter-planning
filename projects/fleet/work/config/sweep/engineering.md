# Sweep engineering

Derives from `epic:config/sweep`.

## What already holds

- Settings entries and lifetimes from `epic:config/runtime`: a `pass` or `session` key in either daemon's registry is an
  entry, seeded from the file and changed through its own daemon's API, with no per-key store code. The hub accepts only
  `pass` entries. A runner's `LoopContext` is rebuilt when its host or runner revision moves.
- `engineering:config/promoted-constant-lifetime` and `engineering:config/runtime/paired-settings-checked`.
- Records are read on use: a forge adapter is built per repository record and cached by the revisions of the repository,
  its forge, its credential, and its secret; a work-source adapter per work-source record. A landing visit captures its
  repository's landing terms on its first turn (`flow_submission_terms`).
- A node's fallback defaults are applied where the value is used, never stored in a graph mint. The runner freezes a
  node's retry budget on the lease at mint.
- `epic:advanced-mocking` delivered `runner_offline_after_seconds` as a hub `pass` key.
- Adding an optional config key, a nullable column with a working `downgrade()`, an optional wire field, or an optional
  CLI option is additive under `blizzard/docs/versioning.md`.

## Brief requirements

- engineering:today-defaults — Every promoted key's default equals the constant it replaces, so a daemon that sets
  nothing behaves as before. Serves `product:constants-promoted`.
- engineering:unit-suffix — A key, field, or node key the epic adds ends in its unit (`_seconds`, `_days`, `_bytes`,
  `_chars`, `_pct`); a count has no suffix. Keys that exist today keep their spelling.
- engineering:additive-only — Every key, record field, node key, column, and wire field the epic adds is optional, so no
  slice is breaking under `blizzard/docs/versioning.md`.

## One read path per knob (engineering:one-read-path)

Each promoted value is read through its daemon's settings or record, and the constant it replaces is deleted: its value
moves into the key's registry declaration, or into the one default a null record field or unset node key reads. No
reader keeps a private copy, so a value cannot be read one way in one place and another way elsewhere. Serves
`product:one-resolution-order`.

Acceptance:

- No reference to a replaced constant remains (`blizzard:typecheck` fails on any reader left behind).

## Node values resolve where used (engineering:node-default-chain)

A node value resolves to the node's own key, then to its daemon's `node_defaults` key, then to the code default
([graph-nodes.md](./spec/graph-nodes.md) §The default chain). It resolves where it is used, so a changed default reaches
every minted graph whose node left the key unset. A runner node's retry budget and time limit are frozen on the lease at
mint. Serves `product:constants-promoted` and `product:one-resolution-order`.

Acceptance:

- For each node key, one test shows the node value winning, one the daemon default, and one the code default.
- A graph minted before a default changes runs with the new default.

## Record fields default when null (engineering:record-field-default)

A repository, forge, or work-source field the epic adds is nullable, and null reads the code default. A record field
reaches the next use of its record: the next adapter build for a forge or work source, the next visit for a repository's
landing term. Serves `product:constants-promoted`.

Acceptance:

- A record created without the field, and one exported and re-applied, both behave as today.
- Clearing a field returns it to the default.

## Pairs inside one daemon (engineering:sweep-pairs)

Each pair below is checked where its values are written, so it holds at boot and at every write of either side, and a
write that breaks it is refused naming both keys: a daemon pair in its daemon's parse, the forge pair in the forge
record's validation at create, patch, clear, and config apply. A null side reads its default, so the check compares the
values in force. Serves `engineering:config/runtime/paired-settings-checked`.

| Pair                                                                              | Rule                                                  |
| --------------------------------------------------------------------------------- | ----------------------------------------------------- |
| `retention.heartbeat_days`, `workers.hung_after_seconds`                          | Heartbeats are kept longer than the cutoff looks back |
| `runner[].overload.backoff_base_seconds`, `runner[].overload.backoff_cap_seconds` | The cap is at least the base                          |
| a forge's `rate_reserve_watching_pct`, `rate_reserve_sweeping_pct`                | Sweeping reserves at least as much as watching        |

The close-drain retry base reads `sweeps.close_drain.interval_seconds`, and the shutdown park expiry in
`runner/lifecycle/model.py` reads `shutdown_drain_seconds`, so neither pair has two sides left to check.

Acceptance:

- A write breaking each pair is refused, and the refusal names both keys.

## Cross-daemon pairs in the accounts (engineering:cross-daemon-accounts)

Each side of a hub and runner pair ([inventory.md](./spec/inventory.md) §Hub and runner values that depend on each
other) states the rule and names the other side's key in its account. Neither daemon checks the other's value
(`decision:config/sweep/hub-settings-runners-follow`). Serves `product:constants-promoted`.

## Worker time limit (engineering:worker-time-limit)

A runner node's time limit bounds one attempt on the wall clock from its lease's mint; heartbeats do not reset it. The
reap step fails a lease past its limit with closure reason `reaped`, which spends a retry; the failure event and the
escalation detail name the limit (`decision:config/sweep/time-limit-spends-retry`). A taken-over or parked lease is not
reaped for its limit. Unset is no limit. Serves `product:constants-promoted`.

Acceptance:

- A live, spawned lease past its limit with a fresh heartbeat is reaped on the first tick when it is neither taken over
  nor parked and the reap brake is off.
- With no limit set, reap behaves as today.

## Worker environment refusals (engineering:worker-env-refusals)

`worker.env` and `worker.env_file` refuse a name blizzard sets itself or one that changes a resumed session's model
([worker-env.md](./spec/worker-env.md)). A refused name in `worker.env` is a refused write; one in the env file fails
the launch naming the file and line. A model-override name in `env_passthrough` is dropped with a startup warning,
because refusing it would break a host file that loads today. Serves `product:worker-env-in-runner-config`.

Acceptance:

- Setting `ANTHROPIC_MODEL` in `worker.env` is refused.
- `ANTHROPIC_MODEL` listed in `env_passthrough` reaches no worker, and startup warns once.

## The account of a knob (engineering:knob-account)

Every promoted key and field has an entry in its daemon's or record's deployment page, and every node key one in
`docs/deployment/graph-node-keys.md`, giving its default, its unit, and what moving it up or down does. Each has a row
in the knob list ([resolution.md](./spec/resolution.md) §The knob list) linking to that entry. A hub `pass` key also has
a web settings catalog entry, which `hub-settings-catalog.model.spec.ts` already requires. Serves
`product:constants-promoted` and `product:constant-inventory`.

Acceptance:

- The knob list guard passes with every key and field the epic adds (`blizzard:docs-references`).
