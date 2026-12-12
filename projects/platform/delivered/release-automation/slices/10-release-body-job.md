---
name: release-body-job
external: github:c5xlabs/winter#45
depends-on:
  - release-workflow
code:
  - winter/crates/test-harness/src/bin/winter-dev/checks.rs::SCRIPTS
---

# Hold back the Homebrew hint in the release body

Add `scripts/release-body.sh` and the `release-body` post-announce job, which removes `cargo-dist`'s Homebrew install
section from the published release body until the tap is live, under `decision:release-automation/release-body`.
Delivers the [GitHub Release body](../spec.md#github-release-body) contract with
[`release-body.sh`](../spec.md#scriptsrelease-bodysh).

## Change

- `release-body.sh <tag>` reads the release body, removes the Homebrew hint as the spec defines it, and writes the
  result back with `gh release edit --notes-file`.
- `release-body.yml` declares the `plan` input, runs the script, and is the only custom job with `contents: write`; it
  references no `secrets.*`.
- `dist-workspace.toml` adds `./release-body` to `post-announce-jobs`, and `release.yml` is regenerated.
- `cargo dev check` runs `bash -n` on `release-body.sh`, and `context/tooling/development.md` lists it.

## Acceptance

- Script tests on a body recorded from the pinned `cargo-dist`, with `gh` replaced by a stub, remove the
  `### Install prebuilt binaries via Homebrew` subsection and its code block, remove the `## Install` heading left
  empty, and leave every other line byte-identical.
- A body with another installer subsection under `## Install` keeps that heading and subsection.
- A body without the hint makes no `gh release edit` call, and the script exits 0.
- A failed `gh release view` or `gh release edit` exits 1 naming the step.
- The generated `release-body` job holds `contents: write` and no other write permission.

## Out of scope

- Deleting the job once the tap is live: `epic:homebrew-tap`.
