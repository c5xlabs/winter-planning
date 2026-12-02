---
name: scale-proof
external: github:paul-gross/blizzard#2606
depends-on:
  - activity-chunks
  - backlog-kind
---

# The stress-scale world

Builds spec [Scale](../spec/starter-package.md#scale): the 100-chunk world and the script that builds the largest world
from it. It delivers `product:fixture-scale`'s copies and rerun bullets and `engineering:bulk-apply`'s round-trip bound
over a whole world. The reach and the times on the reference machine are `reference-timings`'s.

## Change

- `fixtures/scale/` holds a shell with one project, a backlog of 100 issues, and an activity of 100 chunks, each tied to
  one of the issues.
- Its script builds the largest world as one apply of a 100,000-chunk world it generates from those files, or as the
  100-chunk world applied N times with distinct `--prefix` and `--seed` values, and reports each apply's seconds.

## Acceptance

- Over the 100-chunk world, the round trips an apply makes to each table and each service, read by `shell-people`'s
  round-trip counter, are at most its rows divided by the batch size plus a constant (`blizzard-mock:unit-test-scoped`).
- The script with N = 10 gives ten distinct copies with no collision, and rerunning it writes nothing; stopped partway
  and rerun, it finishes the world (`blizzard-mock:e2e`).
- The script generating a world of 1,000 chunks in one apply gives 1,000 chunks, each tied to its own forge issue, and
  rerunning it writes nothing.

## Out of scope

- Reaching 100,000 chunks, and the times: `reference-timings`.
