# Service orchestration requirements

For `epic:running-environments/service-orchestration`.

## Activate built-in providers (product:provider-binding)

A person turns a built-in provider on by giving it configuration, and nothing else selects or overrides it. Under
`decision:builtin-service-providers` only the docker, process-compose, and tmux providers exist;
`decision:running-environments/service-orchestration/provider-activation` settles their order and the refusal of the old
layout.

Acceptance:

- A provider is active exactly when its configuration file exists; no list, flag, or variable activates, deactivates, or
  replaces one.
- Several active providers are called in one fixed order on every command, whatever order their files were created in.
- A workspace that still declares `[capabilities]`, or keeps a provider's configuration under its old extension
  directory, is refused with a message naming the new path for that provider, rather than starting with fewer providers.
- A workspace with no active provider is told so by every `service` command, rather than seeing an empty, healthy
  result.
- Unsupported selections or features produce an explicit refusal rather than backend flag passthrough.
- The binary no longer accepts `--service-orchestrator` or reads `WINTER_SERVICE_ORCHESTRATOR`, under
  `decision:running-environments/service-orchestration/override-removal`.

## Target services precisely (product:precise-service-selection)

An agent can target one service, a scope, or matching services across environments without stopping unrelated services.

Acceptance:

- Segment-aware scope/service globs, multiple operands, and bare-scope selection work consistently for control, status,
  restart, and logs; wildcard feature selection excludes workspace scope unless explicitly selected.
- Mutations require an explicit target; read-only status can inspect all configured scopes, including stopped ones.
- Multi-provider ownership is unambiguous; conflicting claims identify both providers before affected mutation.
- Every provider resolves a target against the services it declares, with one glob meaning for all of them, so every
  glob form that selects today keeps selecting the same services. Acting only on resources its workspace owns — never a
  name that merely begins with a target's, never another workspace's same name — is required of each provider epic.
- Several filters for one scope remain their union, never a whole-scope operation caused by dispatch simplification.
- Invalid restart operands are reported before any restart; unresolvable selections never imply broader work.
- A provider unable to enumerate cross-environment selection is refused clearly or receives correctly resolved targets,
  rather than silently dropping wildcard scopes.

## Explain service lifecycle effects (product:service-control-outcomes)

The engineer can start, stop, and restart selected services with clear shared infrastructure and partial effects.

Acceptance:

- Feature startup ensures workspace infrastructure first; failure there remains unsuccessful even when requested feature
  starts are still attempted. Explicit workspace-only operations do not recurse into feature scopes.
- Feature shutdown leaves shared services running; shared shutdown requires explicit workspace selection.
- Requested startup fan-out stops on its first failed target, while shutdown attempts remaining independent targets;
  outcomes identify completed, failed, skipped, and unattempted work without pretending to roll back earlier starts.
- Restart leaves unrelated services running, states whether it reloads runtime values, and does not imply readiness
  verification that has not occurred.
- Provider shutdown errors, missing prerequisites, and cancellation cannot be presented as verified cleanup success.
- Startup computes each scope's environment once for each `up` or `start` fan-out and reuses it for every call of that
  scope, so a lookup shared by several scopes runs for each; a scope whose environment cannot be computed is not
  launched and is reported as a failed target. `restart` passes no scope values; a provider that needs fresh values
  obtains them with `winter env SCOPE --resolve`. The computation and its refusal are
  `epic:running-environments/scope-environment`'s (`product:external-value-resolution`,
  `product:complete-launch-environment`).
- Every provider call that carries a scope receives the launch environment that
  `epic:running-environments/scope-environment` defines, so caller values never supply another scope's identity.

## Observe state and readiness honestly (product:truthful-service-readiness)

A person can distinguish running, stopped, unhealthy, unprobed, and unobservable services before trusting a scope.
Readiness and preparation enforcement are settled by
`decision:running-environments/service-orchestration/readiness-enforcement`.

Acceptance:

- Status identifies scope and service with state, health, known ports, runtime handle, log location, and start time when
  available; unavailable fields and unsupported observations are explicit, not fabricated.
- Partial provider failure preserves valid observations but marks their incompleteness and returns an unsuccessful
  aggregate observation when promised coverage was not obtained.
- A wait names its selected targets, finite timeout, and the services still unhealthy or unobserved when it gives up. It
  passes only when every selected service is observed and none reports unhealthy; an unprobed service does not hold it,
  but a missing or malformed observation does.
- Provider-native startup gates and Winter's requested wait disclose their different scope and guarantees rather than
  silently granting equivalent readiness.
- Winter records no provision state and does not gate startup on an earlier provision; a passed wait claims only that
  every selected service was observed and none was unhealthy, not that the workload is prepared.

## Read attributable logs fairly (product:aggregate-service-logs)

The engineer can inspect or follow several services without one quiet or long-running stream hiding the others.

Acceptance:

- Single-service output can be read without redundant prefixes; aggregate output identifies scope/service and optionally
  timestamps, with diagnostics kept off the result stream.
- Tail counts, all-backlog selection, relative/absolute time bounds, and inclusive boundaries have documented meanings;
  missing timestamps expose partial filtering instead of inventing times.
- Follow serves every provider's stream fairly; one provider's exit does not terminate its peers, and nonzero exits
  remain visible in the final result. Fairness among one provider's own streams is that provider epic's.
- Backlog ordering, global versus per-service tail behavior, and follow backlog limitations are explicit under
  `decision:running-environments/service-orchestration/log-selection-policy`.
- Cancellation and broken output pipes clean up invocation-owned followers and descendants without stopping the observed
  services; interrupted follow is distinguishable from ordinary completion.

## Discover declared services reliably (product:service-declaration-continuity)

A person declares services in the active providers' configuration and finds the same services at every later invocation.

Acceptance:

- Service catalog membership is separate from runtime observation and ownership; lookup failure is not an empty trusted
  catalog or a known-stopped service without a diagnostic.
- Each declared service keeps its scope and the provider that declares it; a name declared by two providers is reported
  before affected launches.
