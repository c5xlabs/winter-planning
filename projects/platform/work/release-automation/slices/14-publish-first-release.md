---
name: publish-first-release
external: github:c5xlabs/winter#49
depends-on:
  - document-releasing
---

# Publish `v0.1.0` through its candidate

Cut `v0.1.0-rc.1`, then promote it to `v0.1.0`, through the procedure `document-releasing` wrote. Delivers
`decision:release-automation/first-release-acceptance` and the published result of `product:publish-platform-release`.

## Change

- A release pull request runs `cargo dev notes cut 0.1.0` and sets the version to `0.1.0-rc.1`; after it merges, the
  maintainer tags and pushes `v0.1.0-rc.1`.
- After the candidate's release verifies, `release/0.1.0` carries the commit setting `0.1.0`, which is tagged and
  pushed.
- The live tap is not written.

## Acceptance

- GitHub Releases holds `v0.1.0-rc.1` as a prerelease and `v0.1.0` as a release, each with the published assets the spec
  lists, and each run's check, smoke, formula, verify, and body jobs ran and passed.
- `release-check.sh v0.1.0` passed the promotion check against `v0.1.0-rc.1`.
- Each release's attestations name its tag's commit and the `release.yml` run that built it.
- A downloaded `v0.1.0` archive on each target prints `0.1.0` for `winter --version` and has no `sample` command.
- Each release's notes are the `## 0.1.0` section of `CHANGELOG.md`, and its body has no `brew install` line.
