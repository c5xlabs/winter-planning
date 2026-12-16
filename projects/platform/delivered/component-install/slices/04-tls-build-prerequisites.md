---
name: tls-build-prerequisites
external: github:c5xlabs/winter#67
---

# Add the TLS crates and their build prerequisites

Add the HTTPS client crates of `decision:component-install/https-client`, with the `.cargo/config.toml`, prerequisite,
and license changes the spec's [System](../spec.md#system) section names, so `ring` builds for both musl release targets
before any code uses it. Nothing calls the crates yet.

## Change

- `crates/platform/Cargo.toml` gains `ureq` 3.5 with only `rustls-no-provider`, `rustls` 0.23 with `ring`, `std`, and
  `tls12`, and `rustls-native-certs` 0.8.
- `.cargo/config.toml`'s `[env]` sets `CC_x86_64_unknown_linux_musl` and `CC_aarch64_unknown_linux_musl` to `gcc`, not
  forced.
- `context/tooling/development.md` and the prerequisite check of `scripts/bootstrap-dev.sh` add `gcc` for Linux hosts,
  and the gate exercise in `context/verification/exercises.md` injects a missing `gcc`.
- `about.toml`'s `accepted` gains whichever of `Apache-2.0`, `ISC`, and `BSD-3-Clause` it does not yet hold and the new
  graph needs, and enables cargo-about's `ring` workaround; the third-party notices are regenerated (`tool:notices`) and
  carry `ring`'s license texts.
- The change lands with `Change-Note: none`: nothing a person runs changes.

## Acceptance

- The release-smoke production build for the host's musl target, which now compiles `ring`, succeeds:
  `winter:unit-test`.
- The x86_64 and arm64 Linux CI jobs pass, each building its own musl target: `winter:manual-ci`.
- On Linux, bootstrap with no `gcc` on `PATH` stops naming it: `winter:manual-gates`.
- The notices check passes with `accepted` exactly the families the graph needs: `winter:check`.

## Out of scope

- Using the crates belongs to `github-release-source`.
