---
name: adoption-gate
external: github:paul-gross/winter#567
depends-on:
  - extension-set
---

# The adoption gate answers per contribution kind

Adds `Contribution` and `adopts(mode, extension, contribution)`, the one adoption gate of
[extension-set.md](../spec/extension-set.md), Domain, answering by its Adoption table. Delivers
`product:extension-activation`: manifest-based adoption, explicit adoption of a manifest-less standalone, context-only
adoption, and opt-out answer differently; permissive adoption does not activate an unrelated contribution kind; a
manifest-less project that asks for context is adopted for context alone; and adoption follows the declaration and
`adopt_extensions` alone. Delivers the effective eligibility of `engineering:contribution-provenance`. Under
`decision:agent-ready-operation/extension-declarations/adoption-policy`, the mode gates projection, hooks, context, and
checks, and not the dependency graph. Every consumer epic asks this gate; no consumer in this epic does.

## Change

- `crates/core/src/extensions.rs` gains `Contribution` with its nine kinds and `adopts`, a pure function of the mode and
  of the extension's `membership`, `manifest`, `load`, and `entry`. It answers each kind by the row of the Adoption
  table, where `m` is `manifest` and "entry asks" is `load` or `entry` set; a membership the row does not name answers
  no.
- `lib.rs` re-exports `Contribution` and `adopts` by name.
- `context/architecture/structure.md`, Modules: the row of `extensions.rs` names the gate.

## Acceptance

- Unit tests covering every cell of the Adoption table, each kind under `none`, `winter`, and `all`, with `manifest`
  true and false:
  - `Skills`, `Agents`, `ExcludeGlobs` of an `Adopted` member: no, `m`, yes.
  - `Retraction` of an `OptedOut` member: no, `m`, yes; of an `Adopted` member: no under every mode.
  - `Context` of an `Adopted` or `ContextOnly` member: no; `load` not `none` and (entry asks or `m`); `load` not `none`.
    Of an `OptedOut` member: no under every mode.
  - `Hooks`, `Doctor`, `Lint` of an `Adopted` member: no, `m`, `m`.
  - `Requires` of an `Adopted` member: `m` under every mode, `none` included; of any other member: no.
- A unit test: an `Adopted` member with a manifest and `load = "none"` answers no for `Context` and, for every other
  kind, what it answers without `load` set.
- A unit test: a `ContextOnly` member answers yes for `Context` under `winter` and `all`, and no for every other kind
  under every mode.
- Component tests in `crates/core/tests/extensions.rs`, `resolve` then `adopts` over a fixture workspace:
  - under `all`, a manifest-less standalone answers yes for `Skills`, `Agents`, and `ExcludeGlobs`, and no for `Hooks`,
    `Doctor`, `Lint`, and `Requires`.
  - once `winter-ext.toml` is added to its checkout, the next `resolve` makes it answer yes for `Hooks` under `winter`
    and `all`.
  - with `extension = false` added to its entry, it answers yes for `Retraction` under `all` and no for every other
    kind.
  - a manifest-less project with `entry` set answers yes for `Context` under `winter` and no for `Hooks`, `Skills`, and
    `Agents`.
- `cargo dev gate slice` exits 0.

## Out of scope

- Each consumer of the gate: `epic:agent-ready-operation/harness-projection`,
  `epic:agent-ready-operation/extension-management`, `epic:agent-ready-operation/executable-extensions`,
  `epic:agent-ready-operation/agent-model-resolution`, and `epic:agent-ready-operation/dependency-graph`.
- Workspace skills, projected under every mode: `epic:agent-ready-operation/harness-projection`.
