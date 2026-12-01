---
name: release-smoke-job
external: github:c5xlabs/winter#42
depends-on:
  - release-workflow
code:
  - winter/crates/test-harness/src/bin/winter-dev/checks.rs::SCRIPTS
---

# Smoke-test every packaged archive before announcing

Add `scripts/release-smoke.sh` and the `release-smoke` publish job, which runs it on each target's native runner, so a
release whose packaged binary does not run or carries the sample is never announced. Delivers the smoke, layout,
checksum, help, and sample-exclusion parts of `engineering:release-artifacts` and `engineering:release-asset-layout`,
and the execution on the release baseline in `engineering:cli-runtime-baseline`, with
[`release-smoke.sh`](../spec.md#scriptsrelease-smokesh) under `decision:release-automation/release-build-baseline` and
`decision:release-automation/macos-release-signing`.

## Change

- `release-smoke.yml` runs on the four runners in [System](../spec.md#system) with `contents: read`, downloads its
  target's archive and checksum from the workflow's artifacts, and runs `release-smoke.sh`.
- On Linux the run repeats inside the two pinned containers.
- `dist-workspace.toml` adds `./release-smoke` to `publish-jobs`, and `release.yml` is regenerated; the workflow
  declares the `plan` input and references no `secrets.*`.
- `cargo dev check` runs `bash -n` on `release-smoke.sh`, and `context/tooling/development.md` lists it.

## Acceptance

- Script tests on fixture archives fail each check with its named line: a checksum mismatch, a misnamed archive, an
  extra file in the archive, a file from `winter-dev-sample`, help naming a `sample` command, `--version` printing a
  different version, `winter sample` exiting 0, a dynamically linked Linux executable, a macOS executable without a
  signature, and a macOS minimum OS other than 15.0.
- Script tests stub `docker`, and stub `readelf`, `codesign`, and the minimum-OS probe on the operating system where
  they are not native.
- The same tests pass an archive packaged from the production build for the runner's release target: a
  `--target <arch>-unknown-linux-musl` build on Linux, the host build on macOS. Real container runs are proven by
  `rehearse-release`.
- `dist generate --check` passes and the generated announce job needs `release-smoke`.
