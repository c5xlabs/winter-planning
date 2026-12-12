---
name: release-workflow
external: github:c5xlabs/winter#41
depends-on:
  - rename-cli-package
  - license-and-notices
code:
  - winter/Cargo.toml::workspace.package
  - winter/crates/test-harness/src/bin/winter-dev/checks.rs::all
  - winter/crates/test-harness/src/bin/winter-dev/tools.rs::parse_pins
  - winter/crates/test-harness/src/bin/winter-dev/checks.rs::SCRIPTS
---

# Configure cargo-dist behind the release checks

Add the `cargo-dist` configuration, the generated `release.yml`, and `scripts/release-check.sh` as its plan and publish
jobs. Delivers `engineering:release-asset-layout`'s names and the tag, version, promotion, attestation, static-link,
deployment-target, no-replacement, and credential-scope parts of `engineering:release-artifacts`, with
[cargo-dist](../spec.md#cargo-dist), [`release-check.sh`](../spec.md#scriptsrelease-checksh), and the
[release workflow](../spec.md#flows), under `decision:release-automation/release-automation`,
`decision:release-automation/release-targets`, and `decision:release-automation/release-build-baseline`.

## Change

- `dist-workspace.toml` holds the spec's configuration except the smoke, formula, verify, and body jobs, which
  `release-smoke-job`, `release-formula-job`, `release-verify-job`, and `release-body-job` add; `release.yml` is
  generated from it. `cargo-dist` is pinned in `dev-tools.env` at 0.33.1 or earlier and bootstrapped as a
  checksum-verified prebuilt download.
- `[workspace.package]` sets `repository`, `Cargo.toml` adds `[profile.dist]`, and `crates/cli` sets a `description` and
  `[package.metadata.dist] dist = true`; `rust-toolchain.toml` adds the two musl targets.
- `release-check-plan.yml` and `release-check.yml` both run `release-check.sh`, one as the plan job and one as a publish
  job, and `release-check.yml` declares the `plan` input; the `required-jobs` check fails every tag until the four later
  slices have added their jobs, so no release can be announced untested in between.
- `winter-dev-sample` and `winter-test-harness` are excluded from distribution; `.cargo/config.toml` sets the macOS
  deployment target to 15.0; `crates/cli/build.rs` adds `-Wl,-adhoc_codesign` to the x86_64 macOS link, alongside any
  `TARGET` export `launcher-shim` adds there; Linux targets are static musl.
- `cargo dev check` runs `dist generate --check` and `bash -n` on the new script, and `dprint` excludes `release.yml`;
  `context/tooling/development.md` lists both checks.
- No tag is pushed by this slice.

## Acceptance

- Script tests on fixture repositories fail each check with its named line: a malformed tag, a tag that disagrees with
  `Cargo.toml`, a missing `CHANGELOG.md` section, a leftover unreleased note, a stable tag with no candidate, a stable
  tag whose diff from the latest candidate touches a source file, a stable tag whose latest candidate has no published
  prerelease, a tag that already has a GitHub Release (with `gh` replaced by a stub), a configuration missing any
  required job, and one listing a `homebrew` publish job.
- The same tests pass a candidate tag and a stable tag whose diff from the latest candidate changes only versions.
- `dist plan` on a fixture tag lists the four archives with their `.sha256` files, `sha256.sum`, and `winter.rb`, with
  no source tarball and `LICENSE` once; its JSON reports `publish_prereleases` true.
- The generated `release.yml` passes `actionlint`, has no `pull_request` trigger, runs the attestation step in announce
  with the permissions it needs, and lists `custom-release-check` among the jobs announce needs, and runs `cargo-dist`'s
  own jobs on `ubuntu-24.04`.
- Neither release-check workflow references `secrets.*`, and each holds `contents: read`.
- A hand edit to `release.yml` fails `cargo dev check`, and `cargo dev format --write` leaves it unchanged.
- `check.yml` holds no write permission and no secret.
- A test in `cargo dev check` on the two macOS runners asserts that the production executable passes `codesign -v` and
  reports minimum OS 15.0, so the `macos-15-intel` run proves the x86_64 signature.

## Out of scope

- Running packaged binaries, the formula, and published-release checks: `release-smoke-job`, `release-formula-job`, and
  `release-verify-job`. Live runs of the whole workflow: `rehearse-release`.
