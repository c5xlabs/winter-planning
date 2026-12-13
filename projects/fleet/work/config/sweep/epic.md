---
epic: config/sweep
refinement: final
status: in-progress
external: github:paul-gross/blizzard#2756
---

# Sweep

Part of `initiative:config`; its product requirements are in [requirements.md](./requirements.md).

## The problem

Most of the numbers that decide how the fleet behaves are still fixed in code: how long the hub trusts a usage reading,
how many times a GitHub call is retried, how long a worker can go silent before it counts as hung. Each was a reasonable
guess when it was written. When one turns out wrong for a particular fleet, the operator cannot move it; someone has to
change the code, review it, and ship a release.

`persona:harness-engineer` feels this most, because their craft is moving one number and watching what changes. A number
they cannot reach is an experiment they cannot run. And some numbers are wrong at the wrong level: a forge that answers
slowly, a repository with no CI, or a graph step that runs for hours all need their own value, and today there is only
one value for everyone.

Worker environment has the same problem in a smaller corner. To give every worker `PYTEST_XDIST_AUTO_NUM_WORKERS=4`
today, the operator sets the variable on the runner's own process, in a systemd unit or a shell profile, and then names
it in the runner's config so it is copied through. Half of that setup lives outside blizzard.

## The outcome

Every tuning knob in the hub, the runner, and graph execution is listed, and each one can be set by the operator at the
level it belongs to: the whole hub, a host, a workspace, a runner, a harness, a graph node, a repository, a forge, a
work source, or a subscription. Left unset, each keeps today's value, and each says in plain words what moving it does.
Where a value can be stated in more than one place, one written rule says which wins. A worker's environment variables
can be set directly in the runner's config.

## What this epic is not

It does not move numbers that correctness depends on, such as key sizes, wire-format limits, and the limits GitHub
imposes. Nor does it move numbers no operator would change to make the fleet behave differently, such as how long the
web server waits while a daemon stops, short internal polls, database tuning, page sizes, and most call timeouts. Those
stay in code, and promoting one later is a small change when someone has a reason to move it.

It does not record which settings a run used. A setting that must not change under a running worker already says so
through its lifetime, which `epic:config/runtime` delivered, so a worker keeps the values it started with without any
record of them.

It does not reach into the harnesses' own settings, which are theirs to define.
