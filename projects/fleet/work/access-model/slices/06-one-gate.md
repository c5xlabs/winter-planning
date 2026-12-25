---
name: one-gate
external: github:c5xlabs/winter-fleet#2991
depends-on:
  - regate-acts
  - reach-resolution
  - narrowed-store
code:
  - blizzard/src/winter_fleet/hub/api/auth_session.py::require
  - blizzard/src/winter_fleet/hub/api/auth_session.py::require_either
  - blizzard/src/winter_fleet/hub/api/problems.py::permission_required_problem
  - blizzard/src/winter_fleet/wire/auth.py::PermissionRequiredProblem
  - blizzard/src/winter_fleet/hub/api/chunk_dependencies.py::declare_dependency
---

# One gate per route

Replaces today's permission dependencies with the one check of verb against area. It builds [reach.md](../spec/reach.md)
§The check for `engineering:one-check` and `product:verbs`. `Access` and its gates are the seam `epic:access-keys`,
`epic:mcp-server`, and `epic:agent-access` add caller kinds to.

## Change

- Every tenant route declares exactly one `gate` or `member`, with the area its act falls in. An `of_*` locator finds
  the record through stores narrowed to the projects the caller reaches, after a verb held nowhere has been refused.
- A record in a project the caller does not reach answers as a missing one. Any other refusal names the verb and the
  area, in fields and in its `detail`, which both clients print as they stand.
- The cadence, urgency, and dependency rows that need a second verb ask for it in that area. A route whose body names
  several records asks for every one, and a deprecated route takes its replacement's gate.
- `require` and `require_either` are gone from tenant routes. Runner, host, and hub gates are untouched.
- A call that names no project means the only one its caller sees, and a project the caller does not see answers in
  `?project=`, in an ingest's body, and in an ingest's project refusals as one the tenant does not hold.

## Acceptance

- A census fails a tenant route with no gate or two, and one whose declared verb differs from its classification. Verify
  with `blizzard:unit-test-scoped`.
- A member holding `contributor` in one project and nothing else is allowed there, gets a 404 for another project's
  chunk, and a 403 naming the verb, and the area as reach.md words it, for an act they lack. Verify with
  `blizzard:component-test-scoped`.
- Seeded with a role holding only the verbs named, a member ingests and cannot promote, triages the garden and cannot
  change a cadence or pause a chunk, reorders and cannot group, and retires a host and cannot add one. Verify with
  `blizzard:component-test-scoped`.
- A chunk cannot be made to wait on one the caller cannot see, and the answer is that of an unknown chunk. Verify with
  `blizzard:component-test-scoped`.
- The refusal keeps its released type, and its `detail` reads `needs <verb> in <area>`. Verify with
  `blizzard:component-test-scoped` and `blizzard:compat`.
- A batch that names one finding of a project the caller cannot see changes none and answers as for an unknown one.
  Verify with `blizzard:component-test-scoped`.
- Holders of the built-in roles get the same status on every route as before, for a record or project that does not
  exist too: a guest acting on one still gets 403. A route that read its project before its verb — editing a project,
  its landing order, or a work source's link — now refuses a verb held nowhere first, as §The check orders it. A
  malformed request on a record that does not exist answers its 404, as a hidden one does. Verify with
  `blizzard:component-test-scoped`.
- The schema, the web client, the clients' bound contract, and the change note are current. Verify with
  `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:full`, and `blizzard:change-notes`.
