---
name: hub-offline-cutoff
external: github:paul-gross/blizzard#2588
code:
  - blizzard/src/blizzard/hub/domain/runners/registration.py::LiveOfflineCutoff
  - blizzard/src/blizzard/hub/domain/runners/registration.py::RunnerRegistration
  - blizzard/src/blizzard/hub/domain/runners/registration.py::RunnerLiveness
  - blizzard/src/blizzard/hub/config_keys.py::HUB_REGISTRY
  - blizzard/src/blizzard/hub/settings/wiring.py::live_offline_cutoff
  - blizzard/src/blizzard/hub/domain/execution/fleet.py::FleetService
  - blizzard/src/blizzard/hub/domain/execution/wiring.py::fleet_service
  - blizzard/src/blizzard/hub/domain/runners/host_report.py::HostReportService
  - blizzard/src/blizzard/hub/domain/runners/wiring.py::host_report
  - blizzard/src/blizzard/hub/domain/runners/host.py::Host
  - blizzard/src/blizzard/hub/api/hosts.py::registry_view
---

# The runner offline cutoff as a hub setting

Builds the offline cutoff of spec [Presence](../spec/fixture-format.md#presence), delivering
`engineering:offline-cutoff-setting` toward `product:runner-presence`; follows
`decision:advanced-mocking/offline-cutoff-setting`. The default keeps today's five minutes, so no hub changes behaviour
until its setting is changed.

## Change

- The hub settings registry gains `runner_offline_after_seconds`: an `INTEGER` of pass lifetime, default 300.
- `STALE_AFTER` is deleted. Every path that derives a runner's or a host's online state takes the cutoff through the
  `LiveOfflineCutoff` seam over the hub's live config source once per pass or request and passes it as the threshold:
  `FleetService` (runner liveness, which the runners routes read through it, and
  `RunnerRegistration.registration_changes`), `HostReportService` and `Host.report` (reconnect detection), and the hosts
  route (`Host.online`, `Host.connection`). No reader binds a default at construction.
- `EXTERNAL_USAGE_STALE_AFTER` stays fifteen minutes. The hub does not check the setting against the runner's tick
  (`product:config/runtime/independent-daemon-settings`).

## Acceptance

- Left unset, a runner last heard from 4 min 59 s ago reads online and one heard from 5 min 1 s ago reads offline
  (`blizzard:unit-test-scoped`).
- Set to 14400, a runner and a host last heard from 3 h 59 min ago read online through the runner and host lists, and
  their next report is not taken as a reconnect; at 4 h 1 min they read offline through both, and their next report is
  taken as one (`blizzard:component-test-scoped`).
- A value set through `PATCH /api/admin/settings` takes effect on the next pass or request, with no restart
  (`blizzard:component-test-scoped`).
- No reference to `STALE_AFTER` remains; `blizzard:config-contract`, `blizzard:contract-drift`, and `blizzard:typecheck`
  pass with the new key in the hub's config contract.

## Out of scope

- A feature env's hub setting it to four hours: `env-up-shell`.
