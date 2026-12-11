---
name: shell-people
external: github:paul-gross/blizzard#2594
depends-on:
  - apply-engine
code:
  - blizzard-mock/src/blizzard_mock/mock_data/internal/reflected_store.py::ReflectedStore
  - blizzard-mock/src/blizzard_mock/mock_data/domain/seeding.py::SeedService
---

# Store writes and the shell's people

Builds the apply's direct store path, with the shell's people and invitations as its first records: the ledger timing,
People, and Batching of spec [Flows](../spec/fixture-format.md#flows), the ledger's `pending` rows of
[Data](../spec/fixture-format.md#data), and the people and invitations rows of
[System](../spec/fixture-format.md#system). It delivers `engineering:bulk-apply`'s round-trip bound for store writes,
and serves `product:fixture-reconcile`'s person-adoption bullet and `product:fixture-modules`, under
`decision:advanced-mocking/people-without-sign-in`.

## Change

- A store writer every kind with store records uses. Rows reach a store in multi-row inserts of at most the store's
  parameter limit, inside one transaction per store, after one read query per table and one schema check per table;
  counters a write must advance are reserved for the whole batch. An apply opens only the stores its records are written
  to.
- Before a store batch, its ledger rows are committed `pending` with their `minted_id` chosen; the batch commits in one
  transaction; then the rows are marked `done`. Step 3 reads a `pending` row as held when the store holds its
  `minted_id`, and as to be created under it otherwise; `fixture check` reads them the same way and writes none.
- A test counter of the round trips an apply makes to each table and each service, for every later kind's per-batch
  check.
- A shell's people are written as a `users` row and a `membership_facts` row in the tenant, with `role` and `set_by`
  `operator`, and its invitations with `created_by` `operator` and the `token_hash` of a token never issued. Step 3
  resolves a person by `username`: a user the hub holds is adopted and compared, and a membership the tenant lacks is
  added. It refuses a person whose email a user under another username holds, naming both usernames.
- The apply engine's interim refusal of `people` and `invitations` goes.

## Acceptance

- A shell with people and an invitation creates them, and they read as the tenant's members and invitation through the
  hub's API (`blizzard-mock:e2e`).
- A person under a username the hub holds is adopted and compared; declared with a different `role`, it is reported
  unreconciled naming `role`, and nothing is written for it.
- A person whose email a user under another username holds is refused, naming both usernames, before any write.
- A write failure injected after a batch's `pending` rows are committed, and one after its store transaction commits,
  each exit 4; rerunning the same command finishes the apply and creates nothing twice.
- Writing N people takes one insert statement per table for each batch of rows, not one per row, read by the round-trip
  counter (`blizzard-mock:unit-test-scoped`).
- A second apply writes nothing to the store or the ledger.

## Out of scope

- Each other kind's store records: that kind's slice.
