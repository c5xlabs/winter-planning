---
name: definition-parser
external: github:c5xlabs/winter-fleet#3086
code:
  - blizzard/src/winter_fleet/hub/domain/graph/model.py::SessionDecl
  - blizzard/src/winter_fleet/hub/domain/graph/model.py::SESSION_KNOWN_KEYS
---

# The definition parser

Adds the one parser and renderer of a sentinel's definition. Delivers `engineering:definition-parser` and
`engineering:session-settings-shared`, for `product:definition-file` and `product:inline-settings`. Spec
[definition.md](../spec/definition.md#the-file). Nothing calls it yet, so it needs no flag.

## Change

- `hub/domain/sentinels/definition.py` adds `SentinelDefinition`, `parse`, which answers every fault with its path, and
  `render`.
- The `session` key goes through `SessionDecl`'s own parser unchanged. The defaults in the spec's table are filled in
  when a session is given its settings, and never written into the definition.
- A graph's sessions parse as they do today.

## Acceptance

- A document with three mistakes answers three faults, each naming its path, and an unknown key is one of them
  (`blizzard:unit-test-scoped`).
- `parse(render(d))` equals `d` for definitions with every key, with only the required ones, and with instructions of
  several lines (`blizzard:unit-test-scoped`).
- Every key in `SESSION_KNOWN_KEYS` is accepted in a sentinel's `session` and reads to the same value as in a graph; the
  test takes the keys from that set, so a key added later is covered (`blizzard:unit-test-scoped`).
- With neither `rotate` nor `compaction_window`, the settings handed out are 250,000 tokens and `auto`, and a `rotate`
  with only `max_invocations` still gets 250,000 (`blizzard:unit-test-scoped`).
