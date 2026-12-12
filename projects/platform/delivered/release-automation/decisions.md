# Winter release automation decisions

## Release body (decision:release-automation/release-body)

**Decider:** engineering

Each release keeps the body `cargo-dist` composes, and a post-announce job removes its Homebrew install hint until
`epic:homebrew-tap` publishes to `c5xlabs/tap`, which deletes that job. `cargo-dist` has no setting to drop the hint,
and a published release must not tell people to run a `brew install` that fails.

## Per-repository release tooling (decision:release-automation/per-repo-release-tooling)

**Decider:** product owner and engineering

Each command-line product implements its release checks, change-note tooling, and release workflow in its own
repository, following the policy and asset layout written once in `c5xlabs/winter-context`, rather than calling a shared
tool or reusable workflow. With only the platform releasing, a shared tool would be designed for one consumer, so the
duplicated checks are consolidated once a second product's adoption shows what is common.

## Package name (decision:release-automation/package-name)

**Decider:** engineering

The platform's packaged crate is renamed from `winter-cli` to `winter`, so its archive, formula, and executable share
one name, because `cargo-dist` names archives and formulas after the package rather than the binary. Every product names
its packaged crate after its executable, keeping the asset layout keyed by one name.

## First release acceptance (decision:release-automation/first-release-acceptance)

**Decider:** product owner and engineering

This epic publishes the platform's first real release, `v0.1.0` through the candidate `v0.1.0-rc.1`, to GitHub Releases,
and verifies its Homebrew formula only in a throwaway tap; publishing to the live `c5xlabs/tap` is `epic:homebrew-tap`.
Component fetching needs real published assets now, while the live tap can follow once the formula is proven, and with
no earlier release the upgrade smoke test starts from a controlled prior-version fixture.

## Distribution license (decision:release-automation/distribution-license)

**Decider:** product owner and repository owner

`c5xlabs/winter` and its released binaries are licensed under FSL-1.1-ALv2, matching the suite's other repositories.
Each release archive carries the license and the notices of the third-party crates compiled into the binary, and the
Homebrew formula declares `FSL-1.1-ALv2`.

## macOS release signing (decision:release-automation/macos-release-signing)

**Decider:** product owner and repository owner

The first macOS releases carry only an ad-hoc signature, without Developer ID signing or notarization, because Homebrew
and `winter install` download without the quarantine flag that triggers Gatekeeper's check. Apple's linker applies it to
arm64 output and the x86_64 build requests it explicitly; an archive downloaded through a browser needs one documented
step to clear the flag, and Developer ID is revisited when manual download becomes a primary channel.

## Release build baseline (decision:release-automation/release-build-baseline)

**Decider:** engineering

Linux releases are statically linked against musl, so they carry no glibc floor, and the smoke test runs them in a
minimal and an old-stable distribution container to prove it. The macOS minimum is the oldest GitHub-hosted arm64 image
the smoke test runs on, fixed as the build's deployment target so the promise never exceeds what is executed; Intel
macOS builds to the same target and runs on `macos-15-intel`, the last Intel image, with all four targets on native
runners and no emulation.

## Homebrew publishing (decision:release-automation/homebrew-publishing)

**Decider:** engineering and repository owner

The platform's generated formula follows `decision:homebrew-channel` for tap ownership, publication order, scoped
automation credentials, and maintainer approval, so formula publication references only verified releases.

## Release automation (decision:release-automation/release-automation)

**Decider:** engineering and repository owner

Use `cargo-dist` for Rust CLI release builds, archives, checksums, GitHub Actions release workflows, GitHub Release
assets, and Homebrew formula generation rather than maintaining custom CLI release tooling. Repository-owned
verification remains responsible for executing packaged binaries on all four targets and proving that installations
exclude the development sample; tooling selection does not settle signing, versioning, or publishing credentials.

## Release targets (decision:release-automation/release-targets)

Initial prebuilt releases and Homebrew installation support macOS and Linux, each on x86_64 (AMD64) and ARM64 (aarch64),
covering the four developer-machine and server targets without adding Windows or 32-bit support. Intel macOS is retired
when GitHub retires its last Intel-hosted macOS runner, because every target must run the packaged executable's help and
version smoke tests and cross-compilation alone is not sufficient verification.
