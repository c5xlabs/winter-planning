# Agents that act on the hub decisions

## Instructions can change after approval (decision:agent-access/changed-instructions)

**Decider:** product owner

Work reads its issue when it runs, so someone who can edit that issue can change what an agent-operator is told after
its person approved it. The risk is accepted: whoever can edit the issues of a linked source is trusted with the work
they describe.

## Runners are trusted, at an accepted risk (decision:agent-access/runners-trusted)

**Decider:** product owner

Every runner is trusted with privileged access, regardless of who owns the machine it is on. The risk is accepted: that
person, or another agent working on the same machine, could take the credential of work running there and act with it
until its step ends, beyond anything they were granted. Only someone holding `runner:add` can bring a runner in, which
is the safeguard for now, and `epic:untrusted-runners` would lift the need to trust the machine.

## No verb is closed to agents (decision:agent-access/no-reserved-acts)

**Decider:** product owner

No verb is closed to agents, and an agent may act as a hub administrator when its person is one. The aim is a factory
that manages itself, and every act kept for people is a place where it stops and waits for one. The operator still
decides how far each agent reaches through the role it is given. Creating access keys and approving connections are the
exception (`decision:access-keys/people-create-keys`).

## When the queuer's authority changes (decision:agent-access/queuer-leaves)

**Decider:** product owner

A person's removal stops their work from starting, whether it runs on their behalf or as an identity. A demotion does
not: the work starts and is refused what its person may no longer do. Either way a session already running finishes its
step, as `decision:access-model/checked-at-start` sets for all work. No work starts with authority its person no longer
holds, or after their membership ends.
