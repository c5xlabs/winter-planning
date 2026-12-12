---
epic: runner-transactions
refinement: final
status: in-progress
external: github:paul-gross/blizzard#2739
---

# Runner transactions

A standalone epic; its product requirements are in [requirements.md](./requirements.md).

## The problem

An agent adding a write to the runner (`persona:fleet-agent`) that must commit alongside another repository's write has
to learn which of seven ways to share a transaction this write should take, and the runner offers each of them as a
precedent. An admission, a settings apply, a copy, a removal, and a local pause each hand their members a handle of
their own type, which every member turns back into a bare database connection without checking that the handle is still
open or that its own store made it. A lease's writers and a takeover's writers share a checked unit instead. Several
store methods skip the question and write another concept's rows themselves, so the lease store writes the lease's token
and the transcript's segments because nobody else could join its transaction. Each path is correct where it stands.
Together they teach a newcomer that any of them will do, and the rule the hub follows says in so many words that the
runner is outside it.

Everything holds today only because every behavior test runs on SQLite, whose single writer lock serializes every write
whether or not the code asked it to. The runner also runs on Postgres, where two of the daemon's own threads writing the
same rows are serialized only by the locks a unit actually takes. A read-then-write that no lock covers there can lose
an update, and nothing in the runner says which writes declare a lock, or checks that a write ran under the lock it
needed.

The hub met the same problem and solved it in `epic:transactions`, which left the runner store out of scope. This epic
is the runner's half.

## The outcome

The runner reaches the same final state as the hub in how it changes its own data. A write that must commit with another
opens one unit of work, and every repository joins it the same way. A decision that must win exactly once locks what it
reads, in one declared order, before it reads, and every write that needs a lock is refused when its unit does not hold
it, on SQLite as on Postgres. Each repository writes only its own facts; a write spanning several concepts is composed
by the domain, not by one adapter writing for its siblings. And the locking that SQLite makes true by construction is
shown to hold on Postgres.

A runner killed in the middle of any of these writes recovers exactly as it does today.

## What this epic is not

Sharing one runner database between daemons. Each database is written by one daemon, plus the runner's offline CLI while
the host is stopped; the locks this epic declares guard the daemon's own threads against each other, not a second
daemon.

Nor does it change what the runner does, the hub's write path beyond lifting its shared machinery, the runner's crash
points or their recovery, or the Go runner daemon (`initiative:go-runner-daemon`), whose store is its own.

## Depends on

- `product:transactions/one-way-to-write`, whose unit of work this epic gives the runner.
