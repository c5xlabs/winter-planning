---
name: canonical-parse
external: github:paul-gross/winter#582
depends-on:
  - module-scaffold
  - yaml-reader
---

# Parse a canonical agent file's text

Adds `canonical::parse` and `ParseError`: the text of one agent file, with its stem, read into a `CanonicalAgent` or the
first failure. Builds `parse` and `ParseError` of [canonical-agent.md](../spec/canonical-agent.md), Domain, and its
Parsing section apart from the YAML row, which `read_yaml` implements. Delivers the recognition and malformed-input
bullet and the omitted- and unknown-field bullet of `product:canonical-agent-input`, and the parsing side of
`engineering:native-field-accounting`, under
`decision:agent-ready-operation/agent-model-resolution/canonical-compatibility` and
`decision:agent-ready-operation/agent-names`, whose `NameUnsafe` refusal is a registered deviation.

## Change

- `parse(text, stem)` finds the opening and closing lines, the frontmatter, and the body as Parsing gives them, reads
  the frontmatter with `read_yaml`, and checks the top level, `name`, `description`, `model`, `tools`, and the three
  blocks in the order of the rows, the first failure being the error.
- `ParseError` holds the variants of canonical-agent.md, Domain; each message names the field or step that failed and,
  where the variant carries one, the type found or the name refused. `Yaml` carries the message of `YamlError::Refused`,
  and `Unbuildable` that of `YamlError::Unbuildable`.
- The `claude`, `codex`, and `opencode` blocks are kept as written, key order and YAML types included; any other
  top-level key is ignored without a message.
- `lib.rs` re-exports `parse` and `ParseError` on the `canonical` line.

## Acceptance

- A unit test: a file with `name`, `description`, `model`, a `tools` list, the three blocks, and a body parses to each
  field; a block keeps its key order, and its `on:` key is the key `true`; an unknown top-level key changes nothing.
- Unit tests of the frame: text not starting with `---` is `NoFrontmatter`; `---x` opens, and the rest of its line is
  dropped; no closing line is `Unclosed`; a closing line of `---` between spaces closes; the body is the lines after it
  with leading newlines removed and nothing else changed, its trailing newline kept.
- Unit tests of the top level: an empty frontmatter is `NotMapping` with null found; a list is `NotMapping` with a
  sequence found.
- Unit tests of `name`: absent, `null`, `""`, `0`, `0.0`, `false`, `no`, `[]`, and `{}` each give the stem; `5` is
  `NameType`; `a/b`, `a\b`, `.`, and `..` are `NameUnsafe`, and so is the stem `..` when `name` is absent.
- Unit tests of `description`: absent and `""` are `DescriptionMissing`; `5` is `DescriptionType`.
- Unit tests of `model`: absent and `null` give `sonnet`; `false` and `0` are `ModelType`; `""` is `ModelEmpty`; an
  unknown label such as `mystery` is kept unchecked.
- Unit tests of `tools`: absent and `null` give none; `"*"` gives `All`; `[]` gives an empty `List`; `[Read, 3]` is
  `ToolsItem`; `Read, Grep` is `ToolsType`.
- Unit tests of the blocks: `codex:` with no value is `BlockNotMapping` for codex with null found; `claude: 3` is
  `BlockNotMapping` for claude with an int found.
- A unit test of the order: a file whose `name` is `5` and whose `description` is absent fails with `NameType`.
- A unit test: a frontmatter with a YAML syntax error is `Yaml`, carrying the message `read_yaml` returns for it; a
  frontmatter with `created: 2024-02-30` is `Unbuildable`.
- `cargo dev gate slice` exits 0.

## Out of scope

- Which files are agents, reading their bytes, and the stem: `agent-walk`.
- Reporting a failed parse to a user: `agents-command`, `override-check`, and
  `epic:agent-ready-operation/harness-projection`.
