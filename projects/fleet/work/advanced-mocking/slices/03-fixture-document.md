---
name: fixture-document
external: github:paul-gross/blizzard#2590
code:
  - blizzard-mock/src/blizzard_mock/mock_data/cli.py::fixture
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/chunk_seed.py::STATUSES
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/chunk_seed.py::ESCALATION_CAUSES
---

# Fixture models, parsing, and generated filler

Builds the fixture document: the models and enum mirrors of spec [Domain](../spec/fixture-format.md#domain), the
`--prefix` rewriting of [Keys and references](../spec/fixture-format.md#keys-and-references),
[Variables](../spec/fixture-format.md#variables), [Time](../spec/fixture-format.md#time),
[Generated filler](../spec/fixture-format.md#generated-filler), steps 1 and 2 of
[System](../spec/fixture-format.md#system), and `fixture schema` of [CLI](../spec/fixture-format.md#cli). It serves
`product:fixture-files`, `product:fixture-modules`, `product:fixture-composition`, `product:fixture-targets`, and
`product:generated-filler`, and lands the library's files of spec [System](../spec/starter-package.md#system) as data.
It writes nothing to an env, and nothing applies a parsed fixture yet.

## Change

- Pydantic models for the seven kinds, every one `extra="forbid"`, discriminated by `kind`, with chunks discriminated by
  `status`.
- The enums of spec [Domain](../spec/fixture-format.md#domain), each mirroring a blizzard enum by value, under a new
  contract test that runs where blizzard is installed beside mock-data, as `tests/test_wire_parity.py` does. It reads
  `get_args` for a `Literal`, the members for an enum, and `get_args(UsageKind.__value__)`. `STATUSES` and
  `ESCALATION_CAUSES` move under the same test.
- Parsing substitutes `${NAME}` from a mapping of env variables it is given, reads `kind`, and validates against that
  kind's model. Every refusal names the file and line.
- Files are sorted by kind (shell, codebase, backlog, graphs, gardening, runners, activity), whatever their names.
- `--prefix` rewrites the fields of the Keys and references table and every reference to a record declared in the same
  set. Forges, `api_base`, repository `owner`, `self`, packaged graph names, and references to records the set does not
  declare are left as written.
- Relative times (`-3h`, `-2d4h`, `-2d+40m`, `+40m`, `now`) resolve against one apply instant.
- Generators for `TextFiller`, `ThreadFiller`, `UsageFiller`, `EventFiller`, and `Transcript`, each seeded by
  `hash(seed, prefix, key, field)` with a default seed of 1.
- `fixture schema` prints the JSON Schema the models export, and `fixtures/schema.json` holds it.
- `fixtures/env/shell.yaml` and `fixtures/starter/` hold this epic's `assets/env/shell.yaml` and `assets/starter/`
  files, which nothing applies yet.

## Acceptance

- Every `fixtures/**/*.yaml` file parses and validates with no refusal, checked by a test that globs the folder, so a
  file added later is held to it too (`blizzard-mock:unit-test-scoped`).
- A field the kind does not hold is refused naming the kind, and any unknown field, and any unset `${NAME}`, is refused
  at its file and line.
- A set of files of every kind, named in reverse order, comes out in kind order.
- A shell, backlog, and activity set rewritten with `p17-` carries the prefix on every field the table lists and on
  every reference to a record it declares, and on nothing else.
- Each generator gives the same output, byte for byte, for the same inputs, and output of the same shape (turns,
  comments, rows, events) but different text under another seed. A transcript of generated turns ends on the turn its
  `then` spells out; a usage filler of `every: 1h, for: 7d` gives 168 rows ending at the apply instant.
- The contract test fails when a planted enum value differs from blizzard's (`blizzard-mock:unit-test`).
- `fixture schema` prints exactly `fixtures/schema.json`, and that schema accepts every `fixtures/**/*.yaml` file.
- `blizzard-mock:typecheck` and `blizzard-mock:lint` pass.

## Out of scope

- Resolving references against an env, planning, and writing: `apply-engine` and each kind's slice.
- Replacing the `fixture apply` and `fixture list` stubs: `apply-engine`.
