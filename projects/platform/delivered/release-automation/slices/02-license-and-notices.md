---
name: license-and-notices
external: github:c5xlabs/winter#37
depends-on:
  - rename-cli-package
code:
  - winter/Cargo.toml::workspace.package
  - winter/crates/test-harness/src/bin/winter-dev/checks.rs::all
  - winter/crates/test-harness/src/bin/winter-dev/tools.rs::parse_pins
---

# License the repository and generate third-party notices

Add the FSL-1.1-ALv2 license and a generated notices file for the crates compiled into the production `winter`, under
`decision:release-automation/distribution-license`. Delivers the license and notices parts of
`engineering:release-artifacts` and `product:publish-platform-release`, with `LICENSE`, `about.toml`, and the generated
file from [System](../spec.md#system).

## Change

- `LICENSE` holds the FSL-1.1-ALv2 text the suite's other repositories carry; `[workspace.package]` sets
  `license = "FSL-1.1-ALv2"` and `publish = false`, and every package inherits both, so `about.toml` ignores workspace
  crates as private.
- `cargo dev notices` writes `THIRD-PARTY-NOTICES.md` from the production dependency graph of package `winter` (default
  features, the four release targets), excluding workspace crates, using `about.toml` and the `about.hbs` template; it
  runs `cargo-about` offline, with `--frozen` and ClearlyDefined lookups off.
- `cargo-about` is pinned in `dev-tools.env` at 0.8.4 or earlier, the last release with a prebuilt `x86_64-apple-darwin`
  download; `scripts/bootstrap-dev.sh` installs it as a checksum-verified prebuilt download, and the pin parser accepts
  the new key.
- `dprint` and `rumdl` exclude `THIRD-PARTY-NOTICES.md`, whose freshness check is its gate.
- `cargo dev check` fails when `THIRD-PARTY-NOTICES.md` differs from what `cargo dev notices` would write;
  `context/tooling/development.md` lists the new operation and `cargo dev notices`.

## Acceptance

- `cargo metadata` reports `FSL-1.1-ALv2` for every workspace package.
- `THIRD-PARTY-NOTICES.md` lists each third-party crate in the production dependency graph, including `clap`, with its
  license text, and lists no workspace crate and no crate reached only through `dev-sample`, `winter-dev-sample`, or
  `winter-test-harness`.
- Changing `[workspace.package] version` and rerunning `cargo dev notices` leaves `THIRD-PARTY-NOTICES.md`
  byte-identical.
- A test adds a dependency to a fixture graph and observes the notices operation fail until `cargo dev notices` is
  rerun.
- `cargo dev notices` succeeds with the network unavailable.
- `cargo dev format --write` leaves `THIRD-PARTY-NOTICES.md` unchanged, and `cargo dev check` passes on it.
- A cold bootstrap on each of the four CI runners stays within the existing bootstrap step limit, and `cargo dev check`
  passes there with the pinned `cargo-about`.
