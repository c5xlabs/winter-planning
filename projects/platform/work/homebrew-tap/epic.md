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
it.

## Depends on

- `epic:release-automation`, for the published release and its verified formula.
