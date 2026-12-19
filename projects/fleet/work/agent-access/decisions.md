# Agents that act on the hub decisions

## When the queuer's authority changes (decision:agent-access/queuer-leaves)

**Decider:** product owner

A person's removal stops their work from starting, whether it runs on their behalf or as an identity. A demotion does
not: the work starts and is refused what its person may no longer do. Either way a session already running finishes its
step, as `decision:access-model/checked-at-start` sets for all work. No work starts with authority its person no longer
holds, or after their membership ends.
