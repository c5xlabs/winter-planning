# Workspace diagnostics requirements

For `epic:agent-ready-operation/workspace-diagnostics`.

## Locate workspace health problems (product:workspace-health-inventory)

An engineer can see, in one run, which part of the workspace is unhealthy and which repository, environment,
declaration, or projection it concerns.

Acceptance:

- Results come in the reference tool's order and with its names and sources: `core` (the git binary and its version, the
  configuration file, each declared project and standalone repository, each environment's worktrees and branches, broken
  harness symlinks, the `AGENTS.md`/`CLAUDE.md` pair); `port` (capacity and registry drift); `env-vars` (named bands no
  environment uses); the workspace and extension probes; the service providers, after the extension probes; `provision`;
  `skills`; and `agents` (agent copies and tiers, repeated names, and override targets).
- No result checks the Python version, as `decision:agent-ready-operation/workspace-diagnostics/python-probe` sets.
- Each built-in service provider's checks appear under `service-<backend>`, and a workspace with no active provider gets
  one `services` warning, as `decision:running-environments/service-orchestration/doctor-provider-sources` sets; no
  capability result appears.
- The workspace's `[provision]` is checked as the reference tool checks it: each violation is its own failing
  `provision manifest: project` result, a non-empty well-formed table gives one pass, and an empty one gives none; no
  extension manifest's `[provision]` is checked, since `decision:workspace-provision-handlers` removes it.
- Under `adopt_extensions = "none"`, no extension probe and no agent result runs, while the workspace's own probe and
  skills still run.

## Inspect without repairing (product:diagnostic-repair-separation)

An engineer can read every finding before deciding whether to reconcile or repair anything.

Acceptance:

- The built-in checks rewrite no configuration or projection, create no worktree, allocate nothing, install nothing,
  provision nothing, and start no service.
- A failing result may name a remediation, such as `winter ws init <env>`; showing it never runs it.

## Add trusted health checks (product:contributed-health-observations)

A workspace or extension owner can add project-specific checks beside the built-in ones.

Acceptance:

- The workspace's `doctor` probe reports under `project`, and each adopted extension's under its resolved prefix, or its
  name when its manifest fails to load.
- A missing, non-executable, or failing probe, its malformed output lines, and an extension manifest that fails to load
  each become a result of that source without hiding any other source's results, as the executable-extensions invocation
  contract gives them.
- Probes are trusted programs run as the reference tool runs them, with no sandbox and no time limit, under
  `decision:agent-ready-operation/execution-policy`.

## Judge health without reading a terminal (product:actionable-health-outcomes)

An engineer or agent can tell passes, warnings, and failures apart and act on the overall result.

Acceptance:

- The human report groups results under a `[source]` heading in first-seen order, one line per result with its glyph,
  name, and message, and a remediation line only for a failure; it ends with a summary line: the fail, warn, and total
  counts on stderr when any result fails, otherwise the warn and total counts, or the pass count, on stdout.
- `--json` writes a `started` event, one `probe_result` per result with `source`, `name`, `status`, `message`, and
  `remediation`, and a `finished` event with `total`, `fails`, and `warns`.
- The command exits 1 when any result fails and 0 otherwise; warnings alone never fail it.

## Explain failure before checks can run (product:diagnostic-startup-failure)

An engineer whose configuration cannot be loaded learns why, as
`decision:agent-ready-operation/workspace-diagnostics/degraded-startup` sets.

Acceptance:

- Outside a workspace, or with a configuration file that cannot be loaded, the command ends with the ordinary
  configuration error naming the file and cause, exit 1, and no result is reported on stdout, with or without `--json`.
- A run that reaches its checks always reports the configuration file as parsing.
