---
name: backlog-kind
external: github:paul-gross/blizzard#2601
depends-on:
  - shell-people
  - forge-seed-routes
---

# The backlog kind

Builds the backlog kind: its rows of spec [System](../spec/fixture-format.md#system) and
[Keys and references](../spec/fixture-format.md#keys-and-references), the label check of
[Domain](../spec/fixture-format.md#domain), the forge-item comparison of [Report](../spec/fixture-format.md#report), and
hub items and hub-item recovery in [Flows](../spec/fixture-format.md#flows). It delivers `product:fixture-targets`, the
forge's issues for `product:one-world`, the hub-authored work items of `engineering:public-paths`, and the forge's part
of `engineering:bulk-apply`; it serves `product:fixture-reconcile`'s side-effect exception. An issue's and a comment's
`author` names a person of the apply, and a hub item's `pending` ledger row is `shell-people`'s.

## Change

- A backlog fixture's labels, issues (body, labels, author, time, state, and state reason), and comments, written out or
  generated as a thread, go to the forge through `POST /_seed/batch`, in requests of at most a fixed number of items; an
  issue and its comments always travel in one request. Step 4 compares the issues the forge holds through the same route
  with `check`, one request per batch. Step 3 refuses an issue label not declared for its repository in the same apply
  or an earlier one.
- A hub item is posted through `POST /api/work-sources/hub/items?project=<project>`, one per request, after its
  `pending` ledger row with `after_ref`. Step 3 resolves a `pending` row against the tenant's `hub` source as Flows
  says: one candidate is recorded with its minted chunk, none is posted again, and more than one is refused with exit 2
  naming the candidates' refs.

## Acceptance

- A backlog's issues, comments, and labels read back through the forge's REST routes, and ingesting one of its issues
  mints a chunk whose detail shows the issue's title, body, and thread (`blizzard-mock:e2e`).
- One backlog applied with `--prefix p1-` and with `--prefix p2-` gives two copies of every issue under distinct keys
  and numbers, and rerunning either apply writes nothing (`product:fixture-targets`).
- An issue the forge holds, declared with a different title or state, is reported unreconciled naming that field, and
  nothing is written for it.
- An issue with an undeclared label is refused at its line before any write.
- A backlog that takes several requests, applied and stopped after any one of them, then rerun, leaves every issue with
  its whole thread and reports nothing unreconciled.
- A hub item is minted once, and N hub items take N posts, one per item. An apply stopped after the hub item's `POST`
  and before its ledger row is `done`, then rerun, records the item instead of posting it again; with two matching
  candidates the rerun exits 2 naming both refs.
- Writing N issues takes one `check` and one write request per batch of items on a first apply, and a rerun only the
  `check`, read by the round-trip counter (`blizzard-mock:unit-test-scoped`).
