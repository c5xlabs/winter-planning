# Runner transactions requirements

Product requirements for `epic:runner-transactions`.

## One way to write on the runner (product:one-way-to-write)

An agent adding a write to the runner finds one way to open a unit of work, one way for a repository to join it, and one
way to announce what it changed, and they are the hub's, so what it learned writing to one store holds on the other. The
rules it reads state that way for both stores, without a runner exception or a list of known debt.

Acceptance:

- The runner's code offers one precedent for opening a write that spans repositories, and one for a repository joining
  it.
- The rules for writing to a store name the runner as following them, with no legacy clauses.

## Writes hold on Postgres (product:postgres-writes-hold)

An operator who runs a runner on Postgres gets the same outcome from every write as on SQLite: no update is lost and no
decision wins twice because two of the daemon's own activities wrote at once.

Acceptance:

- Every write that must win exactly once on SQLite wins exactly once on Postgres.

## Nothing visible changes (product:no-visible-change)

The runner's write path is not a released surface: no local API route, command, wire model, configuration, or stored
fact changes, and every landing preserves behavior, so removing the old paths is this epic's own last step rather than a
follow-up break.

Acceptance:

- Every route, command, wire model, and configuration a supported client uses behaves as before each landing.
- A runner store written by a build before the epic keeps working with every build after it.

## Recovery unchanged (product:recovery-unchanged)

An operator whose runner is killed in the middle of an admission, a settings apply, a copy between stores, a removal, a
lease mint or closure, or a takeover finds it, on restart, exactly where it would have been before this epic: each write
either landed whole or not at all, and the runner finishes or abandons it as it does today.

Acceptance:

- Every runner crash point recovers as it does before the epic.
