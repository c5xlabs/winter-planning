---
name: use-released-launcher
external: github:paul-gross/blizzard#2883
depends-on:
  - prove-clean-install
code:
  - blizzard/tests/fleet-cli/handoff.py::check
  - blizzard/tests/harness/fleet-cli.ts::prepareFleet
---

# Run the release parity suites without a Winter checkout

Use the [parity launcher](../spec.md#parity-launcher) to meet `engineering:parity-launcher` and the release checks
behind `product:published-clients`. Keep test packages separate from `engineering:client-archives`.

## Change

- Give `scripts/fleet-cli-setup` the verified launcher path for tag jobs, the staged PR exercise and lazy workers.
  Preserve local source setup and the isolated development clients.
- Make `scripts/fleet-cli-package` use the prepared launcher's target in both cache locations and manifest fields. Keep
  parity probes offline, including deliberately missing versions.
- Cover gate, upper-tier and both isolation jobs. Keep unmarked releases operable before the pin move.

## Acceptance

- `blizzard:unit-test-scoped` and `blizzard:ci-workflows`: simulate tag setup with source access refused, locally
  compiled and released launchers, bad pins and repeated setup. Refuse missing or stale target information.
- `fleet-cli:full` and `blizzard:ci`: the PR parity job runs the Python and Playwright callers through the pinned Linux
  musl launcher on a GNU host without fetching Winter source. Development handoff still passes.
