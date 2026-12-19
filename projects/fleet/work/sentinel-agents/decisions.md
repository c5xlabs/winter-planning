# Sentinel agents decisions

## Whether a sentinel counts toward a runner's agents (decision:sentinel-agents/agent-count)

The runner's entry for the sentinels it serves says, so one runner can count its tenant sentinels and not its projects'.
Left out, they do not count: a chunk can hold an agent for an hour, and a runner full of chunks would leave every event
waiting. Subscription, pace, and budget limits apply either way, so not counting never spends past them. **Decider:**
product owner.

## No workspace (decision:sentinel-agents/no-workspace)

A sentinel gets no workspace and no code. It is better at creating work than at doing it: a change it made itself would
skip the build, review and delivery every other change goes through. It also lets any runner serve one without tying up
an environment. The cost is that it judges by what the hub holds, and has to create work to learn anything more from the
code. **Decider:** product owner.

## A new conversation each wake (decision:sentinel-agents/fresh-each-wake)

Each wake starts a new conversation from the sentinel's notes, rather than resuming one that never ends. A model is sent
its whole conversation again on every wake, and providers keep it cheap to resend for an hour at most, so a sentinel
that sleeps between events would pay in full for its entire past each time. Notes also let any runner take a sentinel up
without rebuilding another's session. The cost is that a sentinel remembers only what it wrote down, or goes and looks
up. **Decider:** product owner.

## When a runner loses a sentinel (decision:sentinel-agents/turn-timeout)

A runner that has not been in touch for two minutes loses the sentinel, and so does one whose turn has run for thirty
minutes, a limit a sentinel's definition can change. The first catches a lost machine, the second a turn stuck on a
healthy one. Both are shorter than a worker's hour, because every other event waits behind the one in hand. A turn that
arrives late is kept for reading and never built on. **Decider:** engineering.

## The lifetime scopes (decision:sentinel-agents/scopes)

A sentinel's lifetime scope is the tenant or a project, and nothing finer. It exists only to keep two conversations of
one sentinel from running at the same time, and never limits what the agent may reach, which its access already decides.
**Decider:** product owner.

## What a sentinel may do by itself (decision:sentinel-agents/access-decides)

The role its identity holds decides, as for every other agent, with no separate approval step for sentinels. A second
gate would put the operator back in front of each act a sentinel exists to take off their hands. **Decider:** product
owner.

## No sentinels supplied (decision:sentinel-agents/none-supplied)

A tenant starts with no sentinels, and blizzard ships none, built in or ready to switch on. Which standing jobs are
worth an agent, and how far to trust it, is for each tenant to choose. **Decider:** product owner.
