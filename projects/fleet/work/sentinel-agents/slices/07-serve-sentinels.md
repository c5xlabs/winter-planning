---
name: serve-sentinels
depends-on:
  - define-sentinels
code:
  - blizzard/src/winter_fleet/runner/config_keys.py::HOST_REGISTRY
  - blizzard/src/winter_fleet/wire/runner.py::RunnerRegistrationRequest
  - blizzard/src/winter_fleet/runner/lifecycle/registration.py::Registration
---

# Which sentinels a runner serves

Adds the runner's `sentinels` setting and reports it to the hub. Delivers `engineering:sentinel-binding` for
`product:runner-volunteers` and the counting choice of `product:runner-limits` (`decision:sentinel-agents/agent-count`).
Spec [runner.md](../spec/runner.md#configuration). Nothing acts on it yet.

## Change

- Adds `runner[].sentinels` and `runner[].sentinel_env` to the host file, seeded, edited, and reported as `projects` is.
- The runner sends `sentinels` at registration while the hub's `sentinels` answer is on, and the hub stores it.
- With the flag off, the runner warns once that the keys are not in use and sends nothing.
- `blizzard-mock`'s runner sends the field and its hub keeps it.

## Acceptance

- Each kind of entry parses; a duplicate, a project the tenant lacks, and a counting entry without `agents` are refused
  by name (`blizzard:unit-test-scoped`, `blizzard:component-test-scoped`).
- A runner with `projects = []` and one `sentinels` entry starts and registers (`blizzard:component-test-scoped`).
- A registration without the field is stored as serving none (`blizzard:component-test-scoped`).
- With the flag off the file is accepted, the warning is logged once, and the request has no `sentinels`
  (`blizzard:component-test-scoped`).
- The key is an addition to the configuration contract, and the mock agrees with the wire (`blizzard:config-contract`,
  `blizzard:compat`, `blizzard-mock:unit-test-scoped`).
