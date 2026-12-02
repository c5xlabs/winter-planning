---
name: space-dir
external: github:paul-gross/winter#571
---

# Resolve an artifact kind's directory from `[space]`

Adds `Homes` and `config_model::space_dir` of [exclude-lines.md](../spec/exclude-lines.md), Domain, with the `space_dir`
rule of its Interfaces: the pure lookup that turns a space kind into a directory, which the exclude lines resolve
artifact-kind excludes through and `epic:agent-ready-operation/artifact-space` reuses. Delivers the lookup half of
`product:extension-assets`' artifact-kind bullet (resolved as `[space]` places it, no directory created during lookup).
The unknown-user case follows `decision:reference-crashes`.

## Change

- `crates/core/src/process.rs` gains `Homes { own, user }` as the spec gives it; `lib.rs` re-exports it so the binary
  can build one. Nothing builds or passes it yet.
- `crates/core/src/config_model` gains `space_dir(space, root, homes, kind)`: `at(v, base)` expands a leading `~` from
  `homes.own` and a leading `~user` through `homes.user`, keeps an absolute value, and joins any other onto `base`; the
  kind's directory is `at(kinds[kind], else kind, at(space.root, root))`. An unknown user, or `own` `None` with a lone
  leading `~`, keeps the value as written and reads it as relative.
- It takes no port and creates, reads, and writes nothing. No caller yet: `lib.rs` re-exports `space_dir` by name, as
  exclude-lines.md, Domain, gives it, so the gate's denied dead-code warning does not fire before `exclude-lines` calls
  it.
- `context/architecture/structure.md`: the `config_model.rs` row names `space_dir` and that it is pure.

## Acceptance

- Unit tests of `space_dir` with a fixed `Homes`:
  - the default space root `.winter` and no override give `<root>/.winter/<kind>`;
  - a relative override lands under the space root, an absolute override under itself, an absolute or `~/…` root moves
    every relative kind with it;
  - `~` and `~/x` expand from `own`; `~bob/x` expands through `user("bob")`;
  - `~nobody/x`, for which `user` answers `None`, gives `<base>/~nobody/x`;
  - with `own` `None`, `~/x` gives `<base>/~/x`.
- A unit test: `space_dir` over a `[space]` whose kinds name missing directories returns their paths; it takes no file
  port, so it creates nothing.
- `cargo dev gate slice` exits 0.

## Out of scope

- Turning a kind's directory into an exclude rule: `exclude-lines`.
- Building `Homes` at the composition root and passing it to commands: `exclude-lines-wiring`.
- `winter space`: `epic:agent-ready-operation/artifact-space`.
