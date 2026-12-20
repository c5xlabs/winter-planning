---
name: one-gate
depends-on:
  - reach-resolution
  - narrowed-store
code:
  - blizzard/src/blizzard/hub/api/auth_session.py::require
  - blizzard/src/blizzard/hub/api/auth_session.py::require_either
  - blizzard/src/blizzard/hub/api/problems.py::permission_required_problem
  - blizzard/src/blizzard/wire/auth.py::PermissionRequiredProblem
  - blizzard/src/blizzard/hub/api/chunk_dependencies.py::declare_dependency
---

# One gate per route

Replaces today's permission dependencies with the one check of verb against area. It builds [reach.md](../spec/reach.md)
§The check for `engineering:one-check` and `product:verbs`. `Access` and its gates are the seam `epic:access-keys`,
`epic:mcp-server`, and `epic:agent-access` add caller kinds to.

## Change

- Every tenant route declares exactly one `gate` or `member`, with the area its act falls in. An `of_*` locator finds
  the record through stores narrowed to the projects the caller reaches.
- A record in a project the caller does not reach answers as a missing one. Any other refusal names the verb and the
  area, and `winter hub` and its Click twin print both.
- The cadence, urgency, and dependency rows that need a second verb ask for it in that area.
- `require` and `require_either` are gone from tenant routes. Runner, host, and hub gates are untouched.

## Acceptance

- A census fails a tenant route with no gate or two, and one whose declared verb differs from its classification. Verify
  with `blizzard:unit-test-scoped`.
- A member holding `contributor` in one project and nothing else is allowed there, gets a 404 for another project's
  chunk, and a 403 naming verb and area for an act they lack. Verify with `blizzard:component-test-scoped`.
- Seeded with a role holding only the verbs named, a member ingests and cannot promote, triages the garden and cannot
  change a cadence or pause a chunk, reorders and cannot group, and retires a host and cannot add one. Verify with
  `blizzard:component-test-scoped`.
- A chunk cannot be made to wait on one the caller cannot see, and the answer is that of an unknown chunk. Verify with
  `blizzard:component-test-scoped`.
- Both CLIs print `needs <verb> in <area>` for the refusal. Verify with `fleet-cli:slice`.
- Holders of the built-in roles get the same status on every route as before. Verify with
  `blizzard:component-test-scoped`.
