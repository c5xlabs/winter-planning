---
name: rename-cli-package
external: github:c5xlabs/winter#36
depends-on:
  - epic:cli-foundation
code:
  - winter/crates/cli/Cargo.toml::package
  - winter/crates/test-harness/src/bin/winter-dev/main.rs::build
  - winter/crates/test-harness/src/bin/winter-dev/main.rs::test
  - winter/crates/test-harness/src/bin/winter-dev/checks.rs::CLIPPY_PACKAGES
  - winter/crates/test-harness/src/architecture.rs::ALLOWED
---

# Rename the CLI package to `winter`

Rename the packaged crate from `winter-cli` to `winter` under `decision:release-automation/package-name`, so the archive
and formula names in [cargo-dist](../spec.md#cargo-dist) and `engineering:release-asset-layout` match the executable. No
release machinery is added.

## Change

- `crates/cli/Cargo.toml` names the package `winter`; the binary stays `winter` and the crate path stays `crates/cli`.
- Every package lookup and `-p` selection in `cargo dev`, the Clippy package list, the architecture allowlist, and
  `Cargo.lock` use `winter`.
- `context/architecture/structure.md`, `context/tooling/development.md`, and `context/verification/exercises.md` name
  the package `winter`, including the exercises' `-p` selections and metadata filters; the `scripts/winter-cli` wrapper
  keeps its name.

## Acceptance

- `cargo dev check` passes on all four CI runners.
- `cargo metadata --no-deps` lists a package `winter` with a binary `winter`, and no package `winter-cli`.
- The architecture allowlist self-tests pass with the renamed package, and an injected edge from `winter-platform` to
  `winter` still fails them.
- `scripts/winter-cli --version` prints the workspace version.
- No `Cargo.toml`, `Cargo.lock`, `cargo dev` source, or `-p`/metadata selection names a package `winter-cli`; remaining
  `winter-cli` matches are the `scripts/winter-cli` wrapper, references to it, and `launcher-shim`'s `tools/winter-cli`
  paths.
