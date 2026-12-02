---
name: yaml-reader
external: github:paul-gross/winter#580
depends-on:
  - module-scaffold
---

# Read frontmatter YAML as PyYAML 6.0's safe_load reads it

Adds `yaml::read_yaml`: a YAML library's event stream, which resolves no types of its own, turned into a `YamlValue` by
a resolver Workspace owns. Builds the `yaml.rs` entry of [canonical-agent.md](../spec/canonical-agent.md), Domain, and
the YAML row of its Parsing section. Delivers `engineering:yaml-reading` and serves `product:canonical-agent-input`.

## Change

- `crates/core/Cargo.toml` adds a YAML crate whose parser yields an event stream (scalars with their style, tag, and
  anchor; aliases; sequence and mapping starts and ends) and applies no type resolution, as `engineering:yaml-reading`
  requires; `Cargo.lock` gains its entry, and `context/architecture/structure.md` its dependency row, naming `yaml.rs`
  as its one user.
- `read_yaml` builds one document's `YamlValue`: a plain scalar is typed by the implicit resolvers of PyYAML 6.0's
  `yaml/resolver.py`, which canonical-agent.md, Parsing, makes normative; a quoted or block scalar is a string; an
  explicit standard tag constructs the type Parsing names; an alias is its anchored value; a `<<` key merges a mapping
  in as `safe_load` does. An int is held exactly whatever its size, and `!!binary` decodes as Python's
  `base64.decodebytes` does.
- Each refusal Parsing lists is an `Err`: `YamlError::Unbuildable` for a scalar its type cannot be built from, a
  registered deviation under `decision:reference-crashes`; `YamlError::Refused` for a tag `safe_load`'s constructor does
  not know, a sequence or mapping used as a mapping key, `<<` alone as a value, and a syntax error, which carries the
  library's own message.
- An empty text reads as null. A repeated key keeps its last value, through `YamlMapping`.
- `lib.rs` re-exports `read_yaml` on the `yaml` line.

## Acceptance

- Unit tests of the implicit resolvers, each value as canonical-agent.md, Parsing, gives it: each of the eighteen bool
  spellings, and `yes` quoted as a string; `~`, `null`, `Null`, `NULL`, and an empty value as null; `0b11` as 3, `017`
  as 15, `0x1f` as 31, `1_000` as 1000, `190:20:30` as 685230, and `0o17` as a string; `1.0e+3` as 1000.0, `.inf`,
  `.nan`, and `1e3` as a string; `2024-01-01` as a date and `2024-01-01 10:00:00` as a timestamp; `=`, which the value
  resolver types and `safe_load` refuses, as an error; `123456789012345678901234567890` and `0x1ffffffffffffffffffff` as
  those ints exactly.
- Unit tests of merge keys: `<<: *base` merges the anchored mapping's keys; a key the mapping writes itself wins over a
  merged one; `<<: [*a, *b]` merges both; `key: <<` is an error.
- Unit tests of the explicit standard tags: `!!binary` as a byte string; `!!set` as a set of its keys; `!!omap` and
  `!!pairs` as sequences of pairs; `!!str 1` as a string, `!!int "3"` as 3, and each of `!!float`, `!!bool`, `!!null`,
  `!!seq`, `!!map`, and `!!timestamp` as named; `!custom x` and `!!python/name:os.system` as errors; `!!binary "QQ==@"`
  as the one byte `A`, and `!!binary "Q"` as an error.
- Unit tests: `2024-02-30`, `0000-01-01`, `2024-01-01 25:00:00`, `!!int x`, `!!float x`, `!!bool x`, and `!!timestamp x`
  are each `YamlError::Unbuildable`; `!custom x` and a syntax error are each `YamlError::Refused`.
- A unit test: `{true: a, 1: b, 1.0: c}` reads as one mapping entry, key `true`, value `c`; `on: x` reads with the key
  `true`.
- Unit tests: `a: &x [1, *x]` is `YamlError::Refused`
  (`decision:agent-ready-operation/agent-model-resolution/recursive-values`); a sequence or a mapping as a mapping key
  is an error; a document with an unclosed flow sequence is an `Err` whose message is the library's.
- `cargo dev gate slice` exits 0.

## Out of scope

- Splitting the frontmatter from the body and checking its fields: `canonical-parse`.
- Harness-projection's YAML writer and its check against this reader: `epic:agent-ready-operation/harness-projection`.
