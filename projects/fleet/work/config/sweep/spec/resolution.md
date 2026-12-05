# Resolution order

The one written order, published in `docs/deployment/settings-resolution.md` beside the list of every tuning knob, and
linked from `hub-settings.md`, `runner-settings.md`, `graph-node-keys.md`, and each record's deployment page
(`product:one-resolution-order`, `product:constant-inventory`).

## Domain

| Where a value may be stated                     | Wins, first to last                                                                          |
| ----------------------------------------------- | -------------------------------------------------------------------------------------------- |
| A `boot` key                                    | CLI flag, then environment variable where the key names one, then the file, then the default |
| A `pass` or `session` key (an entry)            | The stored entry, then the default; the file only seeds a key with no entry                  |
| A node value                                    | The node's key, then its daemon's `node_defaults` key, then the default                      |
| A record field (repository, forge, work source) | The record's field, then the default                                                         |
| A captured landing term                         | The term captured on the visit's first turn, until the visit ends                            |
| A worker environment variable                   | `worker.env`, then `worker.env_file`, then a passthrough name, then the base allowlist       |

A hub node's `action_timeout_seconds` is the one node value whose daemon default is not a `node_defaults` key: it falls
back to `action_pass_seconds`, the hub-wide bound it narrows.

"The default" is the one its key or field declares, which equals the constant it replaced
(`engineering:today-defaults`). A default that depends on another setting, such as `workspace[].git_timeout_seconds`
following its workspace's provider, is stated in that key's account.

## The knob list

```text
docs/deployment/settings-resolution.md
§Every tuning knob — one row per knob:
| Knob | Where it lives | Default | Level | Account |
  Knob            the key, record field, or node key, as an operator writes it
  Where it lives  the registry, record, or node kind that declares it
  Default         the declared default
  Level           hub, host, workspace, subscription, runner, harness, graph node, repository, forge, or work source
  Account         a link to the knob's entry (engineering:knob-account)
§Pairs — one row per pair whose two sides must keep a rule:
| First | Second | Rule |
§Left in code — the inventory's "Left in code" list, kept as prose.
```

An entry is a heading whose text is the knob in backticks, on its daemon's settings page, its record's page, or
`graph-node-keys.md`, followed by its default, its unit, and what moving it up or down does.

`tests/guards/test_operator_docs.py` (`blizzard:docs-references`) holds the list to the code:

- every `pass` and `session` key in either registry has a row, and an entry, unless it is in the guard's `UNDOCUMENTED`
  set of live keys whose entry is not written yet; the set may only shrink;
- every field of `RepositoryFields`, `ForgeFields`, `WorkSourceFields`, and `NodeDoc` either has a row or is named in
  the guard's set of fields that are not tuning knobs, so a new field cannot land unclassified;
- every row names a key or field its declarer has, with the default it declares, and its account link resolves;
- for every row of §Pairs, each side's entry links to the other's.
