---
epic: homebrew-tap
refinement: outline
status: planned
---

# Winter Homebrew tap

A standalone epic; it delivers the suite's `product:homebrew-installation` for the platform executable.

## The problem

Once `epic:release-automation` publishes `winter` and proves its formula in a throwaway tap, a person still cannot run
`brew install c5xlabs/tap/winter`: the formula has nowhere live to go, and nothing moves it there when a new release
publishes.

## The outcome

Each verified platform release reaches the `c5xlabs/tap` formula through a pull request a maintainer approves, under
`decision:homebrew-channel`, so a person installs, upgrades, and uninstalls `winter` through Homebrew without building
it. The Homebrew install line that the release notes hold back until the tap is live appears with it.

The tap's write credential reaches only the job that writes the tap. `cargo-dist` passes every repository secret to
every custom release job, so a plain repository secret would reach the smoke, formula, and verify jobs too.

The release check in `c5xlabs/winter` forbids a `homebrew` publish job and requires `release-body`; this epic changes
that check in the same change that adds the one and deletes the other.

## Depends on

- `epic:release-automation`, for the published release and its verified formula.
