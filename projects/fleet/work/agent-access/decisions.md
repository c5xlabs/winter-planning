# Agents that act on the hub decisions

## A subagent's first moments on OpenCode 2 (decision:agent-access/subagent-window)

**Decider:** product owner

OpenCode 2 starts a subagent without its parent's environment, so the driver applies it when it next looks, about a
second later. The gap is accepted: a hub command the subagent runs in that second uses the machine's sign-in if there is
one, so operators are told to keep no personal sign-in on a machine that runs OpenCode 2. The session's permission rules
have the same gap today, and offering no subagents would cost every builder there.

## What an agent acts through (decision:agent-access/agent-surface)

**Decider:** engineering

An agent-operator uses `winter hub` with the credential issued to its step. It already covers everything a person can do
on the hub, and the hub, not the surface, limits the agent; a narrower one would need a command added for each new kind
of work, and would limit nothing the check does not.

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

## One flag until every part has landed (decision:agent-access/one-flag)

**Decider:** engineering

The epic lands behind one flag, `agent-access`, of scope `fleet`, since the hub grants the access and the runner hands
it over. While it is off, every chunk and cadence is a builder, and a runner neither sets `WR_FLEET`, declares
`hub-access`, nor asks for a token, so a session is exactly what it is today. A graph that declares `acts_on_hub` mints,
with a warning that names the flag, and the node is served as one that does not. What is complete without an
agent-operator is not behind it: the tables, the removal of tokens from what a runner stores, the CLI's own rule for a
fleet session, and the events filter. The flag turns on once the checks on who may change such work have landed with the
rest, because work that holds access would otherwise be open to anyone who may edit it.
