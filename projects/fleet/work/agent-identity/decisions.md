# Agent identity and capabilities decisions

## When the queuer's authority changes (decision:agent-identity/queuer-leaves)

**Decider:** product owner

A person's removal or demotion stops their work from starting, whether it runs on their behalf or as an identity, and
leaves a session already running to finish its step, as `decision:access-model/checked-at-start` sets for all work. The
work never keeps authority its person no longer holds, and never outlives their membership.
