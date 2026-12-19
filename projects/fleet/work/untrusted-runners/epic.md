---
epic: untrusted-runners
refinement: outline
status: planned
---

# Untrusted runners

A standalone epic; its requirements are inline below.

## The problem

Every runner in a tenant is trusted with everything the tenant's work touches. Whoever controls a runner's machine can
read the source it checks out and the transcripts its sessions leave, and can use the access of any agent working on it
for as long as that work runs. So a runner is safe to add only when the person behind its machine could be trusted with
all of that, and only an admin may add one.

That holds while an operator owns every machine. It stops holding when a contributor wants to lend their laptop to the
fleet: an automation answering to an admin could land there and put the admin's access within the contributor's reach.
The operator can refuse the laptop or trust it completely, and has nothing in between.

## The outcome

A runner is either **trusted**, belonging to the tenant and taking any of its work as every runner does today, or
**untrusted**, belonging to one person. An untrusted runner is handed only work that needs no more access than its
person already has, so nothing that reaches the machine is beyond them anyway. A contributor can lend a machine to the
fleet, and the operator need not trust it with anything the contributor could not already do.

Work keeps the access it was given wherever it runs. An automation that needs more than a runner's person has goes to
another runner or waits for one; it never starts on that runner with less than it needs
(`decision:untrusted-runners/withheld-not-narrowed`).

## What this epic is not

- A way to make a machine safe. Blizzard chooses what an untrusted runner is given, and does not defend a session from
  the person who controls the machine it runs on.
- A change to whose access work has. That stays with the person the work answers to and the identity it runs as
  (`epic:access-model`), whichever runner takes it.

## Depends on

- `epic:access-model`, for the grants a runner's person and the work are compared by.
- `epic:agent-access`, for work that carries access of its own onto a runner.

## Requirements

### Trusted or untrusted (product:runner-trust)

Every runner is trusted or untrusted, and an untrusted one names the person it belongs to. Runners that exist before
this epic stay trusted. Only someone who could add a trusted runner may make an untrusted one trusted, and a runner
cannot change its own standing.

Acceptance:

- The list of runners shows which are untrusted and whom each belongs to.
- Every runner in place before this epic takes the same work after it.
- A contributor's attempt to make their own runner trusted is refused.

### Only work within its person's access (product:work-within-owner)

An untrusted runner is handed a piece of work only when its person holds all the access that work runs with, and may
already see the project's source and transcripts that the work would bring to the machine.

Acceptance:

- An automation that answers to an admin and runs with `user:manage` never runs on a contributor's runner.
- A contributor's runner takes a chunk in a project they work in, and none from a project they cannot see.
- An automation behaves the same on every runner that takes it, trusted or not.

### Waiting work says why (product:waiting-explained)

Work that no available runner may take waits, and the operator can see that it waits for want of a runner allowed to
take it, not for want of a free one.

Acceptance:

- With only a contributor's runner online, an admin's automation waits, and its detail says which access the runner's
  person lacks.

### A runner follows its person (product:runner-follows-person)

What an untrusted runner may take follows its person's access as it changes, judged each time work is handed out.

Acceptance:

- When a runner's person loses access to a project, the runner takes no more of that project's work.
- When a runner's person leaves the tenant, the runner takes no more work there.

## Open questions

- **Product owner:** Who may add an untrusted runner: any contributor for themselves, or only someone an admin allows.
- **Product owner:** Whether code built on an untrusted runner lands as any other does, or needs a check by someone else
  first, since the person who controls the machine can change what it hands back.
