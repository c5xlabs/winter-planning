# Workspace diagnostics engineering requirements

For `epic:agent-ready-operation/workspace-diagnostics`.

## What already holds

The probe runners of the executable-extensions invocation contract start the workspace and extension probes and parse
their output into results; `services::doctor_checks` of the service-orchestration provider contract gives the provider
results; harness-projection's drift checks give the skill and agent-copy results. This epic orders and reports these,
builds the name and override results from agent-model-resolution's `known_agents` walk, and builds the core, port,
env-vars, and provision checks.

## Brief requirements

- engineering:builtin-diagnostic-authority — The core, port, env-vars, and provision checks read files and run only
  read-only `git` commands; no check takes a workspace lock or writes a file. Serves
  `product:diagnostic-repair-separation`.

## Every check reports, none aborts (engineering:health-result-isolation)

Each check returns its results as values, and a failure inside one check, such as an unreadable directory or a git call
that cannot start, becomes a result of that check rather than ending the run. Where the reference tool ends
`winter doctor` with a traceback, the binary reports a result of that check under `decision:reference-crashes`: a
failing one, except a skill or agent source the reference could not read, which is a warning under
`decision:agent-ready-operation/harness-projection/crash-reports`. Serves `product:workspace-health-inventory` and
`product:actionable-health-outcomes`.

Acceptance:

- A test per check shows a read failure inside it yields a result of that source and the later checks still run.

## Probes judged by their owners (engineering:health-shared-judgement)

The skill, agent-copy, and provider results come from the functions their owning epics give, so `winter doctor` and the
owning command judge the same artifact the same way. The name and override results are built here from
agent-model-resolution's `known_agents` walk, so they read the same agents `ws init` reads. The provision, name, and
override checks keep the reference tool's own judgement: per-violation provision validation, which differs from the
provisioning commands' first-fault refusal, and the reference doctor's name and override rules over every extension,
which differ from `ws init`'s override check. Serves `product:workspace-health-inventory`.
