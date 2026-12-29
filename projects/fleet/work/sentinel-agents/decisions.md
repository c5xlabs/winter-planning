# Sentinel agents decisions

## A small first part (decision:sentinel-agents/first-part)

**Decider:** product owner

The epic first builds the least that lets one operator run a real sentinel: it wakes on a raised proposal or by hand,
handles one event in each conversation, and is defined, stopped, and read from the CLI. It has no notes, no reports, no
page, and no daily limit of its own, and what it spends counts as the runner's. Claude Code runs it first, and OpenCode
2 follows. The parts that keep a sentinel within its access and alone in its role are all in this first part, since a
sentinel without one of them would be unsafe rather than incomplete. A definition that asks for something not yet served
is refused, so nobody relies on a limit that is not kept. The cost is that each event pays for a new conversation, and
that a sentinel forgets what it left for the operator until notes land.

It is tried first under a role of its own in one project, which sees work, reads transcripts, and answers proposals, and
on a test hub, since a flag covers every tenant on a hub. Before that, a person checks on the live harness that a
session can run no other command and read no file.

## No sentinels on OpenCode 1 (decision:sentinel-agents/no-opencode-one)

**Decider:** product owner

A sentinel runs under Claude Code or OpenCode 2, never OpenCode 1. A session is trusted only after its harness has
reported exactly the tools it may use, and OpenCode 1 cannot report the ones from a tool server before the first request
to the model. A weaker check would let a sentinel start on a guess. OpenCode 1 runs workers as before. The cost is that
an operator on OpenCode 1 moves to OpenCode 2 or Claude Code to run a sentinel.

## Landed behind one flag (decision:sentinel-agents/behind-a-flag)

The epic lands behind one `fleet` flag, `sentinels`, off until the whole path works, then on, then retired. A sentinel
half built would hold real access with no time limit, no tool lockdown, or no way to stop it. An operator may turn it on
for their own hub once the first part has landed (`decision:sentinel-agents/first-part`). The hub queues the events and
the runner runs them, so one answer has to cover both. The flag guards what `bzh:flag-hides-behavior` says it does; the
named lease and other parts nothing calls need no guard. The cost is that the routes, keys, and commands are released
before they do anything, and only additions to them are free from then on. **Decider:** engineering.

## How a sentinel is held to the CLI (decision:sentinel-agents/tool-channel)

A sentinel runs the Winter Fleet CLI through one tool the runner supplies, which takes a command's arguments and runs it
with no shell. Allowing a shell and only the CLI's commands in it was tried: Claude Code still ran `ls` and `id` under
such a rule, and its documentation says these rules are no security boundary. The CLI it runs is the native
`winter hub`, which alone gains new commands (`decision:new-client-commands`), so a host whose runners serve sentinels
has the hub client installed beside the runner's. The tool's own server, `winter-fleet runner sentinel-tool`, is a part
of the runner that a harness starts, not a command for a person. **Decider:** engineering.

## Interval wakes keep their own time (decision:sentinel-agents/interval-wakes)

An interval is kept by the sentinels' own pass, which reuses how a cadence reads a spacing and nothing else of it. A
cadence decides what is due from the chunks it minted, and a sentinel's wake mints none. **Decider:** engineering.

## Reports are apart from notes (decision:sentinel-agents/reports-apart)

What a sentinel tells the operator is a report it chooses to send, not its notes and not everything it did. Notes are
what it needs for its next wake, short and rewritten each time, so a message left there would be lost or would crowd
them out. A report sent only on purpose also keeps the feed worth reading. **Decider:** product owner.

## An event is handed over once (decision:sentinel-agents/handed-over-once)

An event counts as processed when a sentinel has started on it, and a time limit stops one that never finishes. Handing
an unfinished event over again would risk doing its work twice, and an event that always fails would block every one
behind it. The cost is that an event cut short stays unfinished unless a person, or a later wake, picks it up.
**Decider:** product owner.

## A sentinel's tools (decision:sentinel-agents/tools)

A sentinel has the Winter Fleet CLI and web lookup, and nothing else. It reads text that others wrote while holding real
access, so it is kept off the machine it runs on, and an empty folder alone would not keep a shell from reading the rest
of the disk. The web stays because judging a proposal or an escalation often means looking something up. **Decider:**
product owner.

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

A runner that has not been in touch for two minutes loses the sentinel. That is shorter than a worker's hour, because
every other event waits behind the one in hand. A turn stuck on a healthy machine is caught by the time limit on each
event (`decision:sentinel-agents/handed-over-once`). **Decider:** engineering.

## The lifetime scopes (decision:sentinel-agents/scopes)

A sentinel's lifetime scope is the tenant or a project, and nothing finer. It exists only to keep two conversations of
one sentinel from running at the same time, and never limits what the agent may reach, which its access already decides.
**Decider:** product owner.

## What a sentinel may do by itself (decision:sentinel-agents/access-decides)

The role its identity holds decides, as for every other agent, with no separate approval step for sentinels. A second
gate would put the operator back in front of each act a sentinel exists to take off their hands. **Decider:** product
owner.

## No sentinels supplied (decision:sentinel-agents/none-supplied)

A tenant starts with no sentinels, and Winter Fleet ships none, built in or ready to switch on. Which standing jobs are
worth an agent, and how far to trust it, is for each tenant to choose. **Decider:** product owner.
