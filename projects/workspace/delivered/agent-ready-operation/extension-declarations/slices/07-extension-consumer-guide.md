---
name: extension-consumer-guide
external: github:paul-gross/winter#570
depends-on:
  - extension-warning
  - membership-over-set
  - adoption-gate
  - manifest-excludes
---

# Contributor guidance for a step that reads extensions

The contributor context of `winter-workspace` gains how a change that reads extensions uses this epic's seam, for the
builders of the consumer epics: `epic:agent-ready-operation/extension-management`,
`epic:agent-ready-operation/executable-extensions`, `epic:agent-ready-operation/agent-model-resolution`,
`epic:agent-ready-operation/harness-projection`, and `epic:agent-ready-operation/dependency-graph`. It states as working
rules what [extension-set.md](../spec/extension-set.md) and [extension-manifest.md](../spec/extension-manifest.md) fix:
one rule set per configuration snapshot under `engineering:contribution-provenance`, and declarations read apart from
acting on them under `engineering:domain-io-boundaries`. It lands once every rule it names holds in the tree.

## Change

- `context/architecture/changes.md` gains a section, An extension consumer:
  - membership comes from the `ExtensionSet` of `extensions::resolve`: resolved once per command, except the two
    resolutions of `ws init`, whose second set `bootstrap::reconcile` keeps bound for its later extension steps, and
    hook dispatch, which resolves at each dispatch, as extension-set.md, Domain, states.
  - whether a step takes a contribution from an extension is `extensions::adopts` for that `Contribution`; no step
    decides it for one extension from `RepositoryCommon::extension`, `adopt_extensions`, or the presence of
    `winter-ext.toml` itself.
  - `winter-ext.toml` is read only through `extensions::manifest::load`, on each use. A failed load is a `RepoError`
    whose message is `RepoMessage::Manifest`, matched by variant, `ExcludesDeclaration` its own kind; what the step does
    with it is its own epic's row of extension-manifest.md, Failure handling.
  - a warning about one extension is a `RepoAction` with `Action::ExtensionWarning`.
- `context/architecture/index.md`: the row of changes.md also routes a change that reads extensions.

## Acceptance

- `grep -n 'An extension consumer' context/architecture/changes.md` prints the section heading, and the section names
  `extensions::resolve`, `extensions::adopts`, `extensions::manifest::load`, `RepoMessage::Manifest`,
  `ExcludesDeclaration`, and `ExtensionWarning`, each of which exists under `crates/core/src` with that name.
- `grep -rn 'common.extension' crates/core/src` prints no line outside `crates/core/src/extensions.rs` and
  `crates/core/src/config_model/`, so the section's rule holds in the tree it lands in.
- `cargo test -p winter-workspace-dev` exits 0: the context-tree rules accept the section and the index row.
- `cargo dev gate slice` exits 0.

## Out of scope

- The steps that follow the guidance: the consumer epics above.
- A topic for extension authors on the manifest format: no source asks for one.
