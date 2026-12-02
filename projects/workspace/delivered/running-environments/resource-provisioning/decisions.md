# Resource provisioning decisions

## Missing environment outcome (decision:running-environments/resource-provisioning/missing-environment-outcome)

**Decider:** product owner

When some selected environments have no directory, `provision` and `clean` run every one that exists, the
workspace-scope handlers once and first, and then report each missing environment with its own error; the run exits 1.
When none of the selected environments exists, nothing runs and the run is refused, as in the reference. The reference
raised at the first missing environment inside its loop over the environments, so the ones after it never ran.

## Partial run reporting (decision:running-environments/resource-provisioning/partial-run-reporting)

**Decider:** product owner

Every selected phase of a `provision` or `clean` run writes its own `started` and `finished` events, also a phase that
is not attempted, whose `finished` names why. `finished` carries `stop`, the precondition, interrupt, or earlier failure
that ended the phase, and `not_attempted`, the handlers that never started. The reference wrote nothing for an
environment after one that raised and named only the aborted stage, so an agent could not tell what was left undone.

## Interrupt closing outcome (decision:running-environments/resource-provisioning/interrupt-closing-outcome)

**Decider:** product owner

`provision` and `clean` defer an interrupt: the running command, which gets the terminal's interrupt itself, is waited
for, nothing later starts, and the closing events are written before the run ends as aborted with exit 1. The reference
ended at once with no closing event, so an interrupted run left no account of what had completed.

## Required service validation (decision:running-environments/resource-provisioning/required-service-validation)

**Decider:** product owner

A required service no active provider declares fails its stage's check, where the reference counted it as down and
started its whole scope. A handler that runs nothing for the action, such as a destroy run's handler with no `destroy`,
adds no required service to the check, where the reference checked them anyway. A malformed service token, or one naming
another environment, refuses the whole invocation before any phase runs, where the reference refused it only on reaching
its stage, after earlier stages and environments had run.

## Preview disclosure (decision:running-environments/resource-provisioning/preview-disclosure)

**Decider:** product owner

`--dry-run` writes the same warnings the run would, including a missing `destroy` and a degraded reset; lists every
resolved working directory (`cwds`), marks shared workspace-scope effects (`shared`) and what it could not verify
(`unverified`) on `plan_handler`; and fails, exit 1, on a missing environment, scope identity, project worktree,
provider, or declared service the run would refuse. The reference planned silently and always finished `ok`.

## Handler identification (decision:running-environments/resource-provisioning/handler-identification)

**Decider:** product owner

`handler_result`, `handler_warn`, and `plan_handler` carry the handler's `name`, and `handler_warn` a `notice` kind, so
two handlers sharing a label are told apart and a warning can be matched without its text. The reference's label alone
could name two handlers.

## Handler environment (decision:running-environments/resource-provisioning/handler-environment)

**Decider:** product owner

A provision handler's commands receive the launch environment a service receives
(`epic:running-environments/scope-environment`): the scope's bands resolved, the caller's stale managed variables
removed, and the scope's lookups run once per environment per invocation, as `service up` runs them. `WINTER_EXT_*`
stays, because existing handler scripts read it. The reference gives only the identity trio over the caller's
environment, so a handler lacked the values its environment's services get and inherited another scope's values from the
shell it ran in.

## Service precondition policy (decision:running-environments/resource-provisioning/service-precondition-policy)

**Decider:** product owner

A handler's `required_services` are started alone, never their whole scope, and then waited for under the rule and
budget of `service up --wait` (`decision:running-environments/service-orchestration/readiness-enforcement`); a service
with no probe passes once it runs. A failed start or wait fails the stage before its handlers run. Services started this
way are left running, and the result says so. The reference counted a running service as satisfied whatever its health,
started the whole owning scope, and did not check again.

## Shared cleanup policy (decision:running-environments/resource-provisioning/shared-cleanup-policy)

**Decider:** product owner

Workspace-scope handlers run at most once per invocation, before any environment's handlers, however many environments
are targeted. Their `destroy`, `reset`, and `clean` run only when explicitly selected by `--name workspace.<name>`; an
environment target alone skips them with a notice naming each. `ws destroy` never runs them. No action prompts, so
people, agents, and scripts get the same behaviour. The reference repeated workspace-scope handlers once per targeted
environment and ran their destroy during `ws destroy` of any one environment, tearing down what every other environment
shares.
