---
name: module-scaffold
external: github:paul-gross/winter#579
---

# The agent_models module and the canonical agent record

Lands, in one change, the shared edits `context/architecture/changes.md` requires first of work built as parallel
changes: the `agent_models` module with its files present, and the record the parallel slices exchange,
`CanonicalAgent`, `Tools`, `YamlValue`, and `YamlMapping` of [canonical-agent.md](../spec/canonical-agent.md), Domain.
The files are those the Domain sections of [tier-table.md](../spec/tier-table.md),
[canonical-agent.md](../spec/canonical-agent.md), [resolution.md](../spec/resolution.md), and
[native-fields.md](../spec/native-fields.md), and the System section of [agents-command.md](../spec/agents-command.md),
name. Shaped by `engineering:domain-io-boundaries`: `agent_models` depends on `config_model`, never the reverse
(tier-table.md), and names no harness type (agents-command.md, System).

## Change

- `lib.rs` declares `agent_models`; `agent_models.rs` declares the `pub(crate)` submodules `yaml`, `canonical`, `tiers`,
  `resolve`, `native`, `matrix`, and `overrides`, each a file under `agent_models/`, empty but `yaml.rs` and
  `canonical.rs`, so each later slice fills a file of its own.
- `yaml.rs` holds `YamlValue`, with one variant for each type canonical-agent.md, Parsing, gives a value: null, bool,
  int of any size held exactly, float, string, byte string, date, timestamp, sequence, mapping, set, and the key and
  value pairs of `!!omap` and `!!pairs`; `YamlType`, the type of a value as `ParseError`'s `found` names it; and
  `YamlMapping`, an ordered map whose keys are `YamlValue`s. Keys compare as the reference's do (canonical-agent.md,
  Domain), so equal numbers are one key across bool, int, and float; a key inserted again keeps its first place and
  takes the last value (Parsing: a repeated key keeps its last value).
- `canonical.rs` holds `CanonicalAgent` and `Tools` as canonical-agent.md, Domain, gives them. `parse`, the walk, and
  their errors are added by later slices.
- `lib.rs` re-exports `YamlValue`, `YamlType`, `YamlMapping`, `CanonicalAgent`, and `Tools` by name, each module's names
  on a `pub use` line of its own, as canonical-agent.md, Domain, states, so none is dead code before a reader lands.
- `context/architecture/structure.md` gains the rows of `agent_models.rs` and `agent_models/`: what each file holds,
  that the module may call `config_model` and the error types of `termination`, that nothing under `config_model` calls
  it, and that it names no harness type.
- No behaviour of any command changes.

## Acceptance

- Unit tests of `YamlMapping`: the keys `true`, `1`, and `1.0`, inserted in that order with three values, are one entry
  at the first place holding the third value; `false`, `0`, and `0.0` likewise; the string `"1"` and the int `1` are two
  keys; distinct keys keep their insertion order; the int 2^64 and the float 2^64 are one key, and the ints 2^64 and
  2^64 + 1 two.
- A unit test: `YamlType` names a distinct type for each `YamlValue` variant.
- `cargo dev gate slice` exits 0.

## Out of scope

- Reading YAML text into a `YamlValue`: `yaml-reader`.
- Parsing an agent file into a `CanonicalAgent`: `canonical-parse`.
