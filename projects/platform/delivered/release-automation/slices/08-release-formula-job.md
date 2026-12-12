---
name: release-formula-job
external: github:c5xlabs/winter#43
depends-on:
  - release-workflow
code:
  - winter/crates/test-harness/src/bin/winter-dev/checks.rs::SCRIPTS
---

# Prove the generated formula in a throwaway tap

Add `scripts/release-formula.sh`, its 0.0.1 fixture, and the `release-formula` publish job, which installs, upgrades,
runs, and uninstalls the generated `winter.rb` from the workflow's own archives on each target. Delivers
`engineering:homebrew-distribution`'s formula checks and the Homebrew sample exclusion of
`engineering:release-artifacts` and `product:publish-platform-release`, with
[`release-formula.sh`](../spec.md#scriptsrelease-formulash), under
`decision:release-automation/first-release-acceptance` and `decision:release-automation/homebrew-publishing`.

## Change

- `release-formula.yml` runs on the four runners with `contents: read`, downloads `winter.rb` and its target's archive,
  and runs `release-formula.sh`; Linux runners install Homebrew at the pinned installer commit first.
- `scripts/release-formula-fixture/` holds the stub 0.0.1 archive and formula.
- The formula declares `license "FSL-1.1-ALv2"`.
- `dist-workspace.toml` adds `./release-formula` to `publish-jobs`, and `release.yml` is regenerated; the workflow
  declares the `plan` input and references no `secrets.*`, and the tap is never written.
- `cargo dev check` runs `bash -n` on `release-formula.sh`, and `context/tooling/development.md` lists it.

## Acceptance

- `release-formula.sh` exits 1 with no Homebrew command run when `CI` is unset.
- Script tests with `brew` replaced by a recording stub show the steps in order, every formula url rewritten to a
  `file://` path under the archive directory with its checksum unchanged, the no-sample step run against the installed
  executable, and the run stopping at the first failing step with that step named.
- A generated `winter.rb` declares `license "FSL-1.1-ALv2"` and depends on no Rust toolchain, Python runtime, or other
  Winter formula.
- `dist generate --check` passes and the generated announce job needs `release-formula`.
