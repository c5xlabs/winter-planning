---
name: turn-sentinels-on
depends-on:
  - prove-the-whole-path
  - edit-as-a-file
  - reports-on-the-board
  - runner-sentinels-page
  - trace-model-runs
  - document-sentinels
  - state-the-domain
  - teach-fleet-users
  - sentinel-handover
code:
  - blizzard/src/winter_fleet/foundation/flags/registry.toml::retired
---

# Turn sentinels on

Turns the `sentinels` flag on for every hub. Completes `product:tenant-defined` for everyone; follows
`decision:sentinel-agents/behind-a-flag` and `bzh:flags-procedure`.

## Change

- The flag's default becomes on, with the change note that names it.
- Tests of the on path run at the default. Tests of the off path stay.
- The operator page no longer says the feature is off.
- A tenant still starts with no sentinel, and a runner still serves none until its configuration says so
  (`decision:sentinel-agents/none-supplied`).

## Acceptance

- The flip and its note pass the flag's checks (`blizzard:flag-lifecycle`, `blizzard:change-notes`).
- A hub and runner upgraded with no configuration change run no sentinel (`blizzard:service-test-scoped`).
- A runner of the release before serves no sentinel against this hub, and works its chunks as it did (`blizzard:compat`,
  `blizzard:service-test-scoped`).
- Against each live harness, under `dangerous` autonomy, neither a command nor a file read succeeds, and web search and
  web fetch both answer (`blizzard:manual-sentinel-lockdown`).
