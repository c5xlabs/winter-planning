---
name: status
external: github:paul-gross/winter#462
depends-on:
  - launch-environment
  - target-resolution
  - process-table
  - log-probe-regex
  - http-port
---

# Status, health probes, and declared ports

Adds Status, Health probes, and Ports of [observation-and-logs.md](../spec/observation-and-logs.md). Delivers the probe,
stopped-not-healthy, uptime, and port bullets of `product:tmux-observation`, and this provider's part of
`product:truthful-service-readiness`. Reporting no port outside 1–65535 is a registered deviation under
`decision:running-environments/provider-tmux/reference-corrections`; a foreign or unmarked session's status is
`decision:running-environments/provider-tmux/recovery-identity`'s. Observation runs no lookup
(`engineering:tmux-environment-boundary`).

## Change

- `services/tmux/status.rs` holds the flow, beside the translation of `log-probe-regex`, and `Tmux::status` calls it.
- Steps 1 to 6: resolve the target; read `Ownership` and, when `Owned`, the panes; compute `R` for each selected service
  with a non-empty `[env]` or a url or cmd probe, and `S` for port expressions; resolve each non-empty mapping, a
  missing reference failing the call; build one `ServiceStatus` per service in declaration order, then the `EnvStatus`.
- A `ProcessError` of the process table, a failing scope or env-file source script, and a failing pane capture of a log
  probe fail the whole call, naming the service where there is one, and the call contributes nothing to the merged
  document; a process-table failure is never read as an absent process
  ([stop-and-recovery.md](../spec/stop-and-recovery.md), Process table).
- `state` and `health` by the Status table: an owned pane with a child is `running`; no probe is `unknown`; `Unmarked`
  is `unknown`; a service not running is `unhealthy`. `handle` is `<session>:<w>.<p>` for an owned present pane;
  `log_path` the file path when captured; `since` null; `port_base` from `WINTER_PORT_BASE` or, for the workspace,
  `WINTER_WORKSPACE_PORT_BASE`.
- Warnings: `Foreign` names the session and its owner; `Unmarked` names the session; an owned session missing panes
  names each `<service>@<w>.<p>` with the `down` then `up` guidance.
- Probes: url resolves its references from the probe env, then one `call.host.http_get` with the timeout or 5 s and the
  `Proxies` read from the snapshot as the row gives them, a final 2xx being healthy; cmd runs `/bin/sh -c` at the launch
  directory with the timeout killing the direct child; log searches the pane's capture or the last 65536 bytes of the
  file with the pattern of `log-probe-regex`; uptime takes the largest elapsed of the pane process's direct children.
- Ports: a literal, or the base plus the offset; reported only within 1–65535.
- `status` defers interrupts; every probe and source call passes `call.interrupts` with `Group::Shared`, and a pending
  interrupt returns at once.

## Acceptance

- Unit tests over a recording `RunPrograms`, a process-table double, and the in-memory host of
  `epic:running-environments/service-orchestration`: an owned pane with a child is `running`; without one `stopped` and,
  with a probe, `unhealthy`; no probe is `unknown`; `Foreign` is `stopped` with a warning naming the owner; `Unmarked`
  is `unknown`; `Absent` is `stopped`.
- Unit tests: a missing pane is `stopped` with the warning naming `<service>@<w>.<p>`; `handle` is set only for an owned
  present pane; `log_path` is set for a captured service whether or not the file exists, and null for pane mode and
  interactive services.
- Unit tests of ports: `8080` gives `[8080]`; `70000` gives `[]`; offset 3 over a base of 5000 gives `[5003]`; the
  workspace scope reads `WINTER_WORKSPACE_PORT_BASE`; no base gives `[]`.
- Unit tests of the url probe: `http://localhost:${PORT}/health` with `PORT` in `R` calls `http_get` with the resolved
  URL and 5 s; 200 is healthy; a final 302, a 500, and `Timeout` are unhealthy; a missing reference is unhealthy with no
  request; both `HTTP_PROXY` and `http_proxy` set gives the lowercase one; `REQUEST_METHOD` drops an uppercase
  `HTTP_PROXY`; an empty lowercase value removes the scheme; `no_proxy` (or `NO_PROXY` when it is unset) reaches
  `http_get` as `Proxies.no_proxy`, the lowercase one winning when both are set.
- Unit tests of the cmd, log, and uptime probes: exit 0 is healthy and exit 1 unhealthy; a file-mode log probe reads at
  most the last 65536 bytes, and an absent file is the empty text; a pane capture failure fails the call; children of 10
  and 40 seconds under `30s` are healthy, none readable is unhealthy, and a failing `ps` is unhealthy.
- Unit tests: an `[env]` value naming a reference that `R` lacks fails the call naming the service and the key; a cmd
  probe whose child outlives a 0.1 s `health.timeout` is unhealthy, and only the direct child is killed; a log probe
  whose pattern the translation refuses is unhealthy; a `WINTER_PORT_BASE` of `50x0` gives a null `port_base` and no
  expression port; an uptime target `5w` is unhealthy.
- Unit tests through `Tmux::status`: the in-memory host's `http_get` answer for the set URL decides the url probe, and
  an unset URL reads unhealthy.
- Unit tests: `pgrep` exiting 2 for a selected service's pane fails `status` naming the service, and reads no state of
  it; a scope source or env-file source script exiting non-zero fails the call.
- A unit test: an interrupt pending during a probe ends the call at once.
- `cargo dev gate slice` exits 0.

## Out of scope

- Merging status documents, `--wait`, and rendering: `epic:running-environments/service-orchestration`.
