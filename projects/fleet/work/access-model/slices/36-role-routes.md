---
name: role-routes
depends-on:
  - config-apply-verbs
  - grant-rules
  - tenant-acts
  - narrowed-stream
---

# A tenant defines its roles

Adds the routes that create and change a role, and declares the epic's flag. It delivers `product:roles` through the API
from the role rows of [surfaces.md](../spec/surfaces.md) §HTTP and [reach.md](../spec/reach.md) §Granting, behind
`project-access` (`decision:access-model/landing`).

## Change

- The registry declares the hub flag `project-access`, off. `POST` and `PATCH /roles` are behind it.
- `GET /roles` is not, and lists each role, its verbs, what the caller may change, and, to a tenant-wide manager, who
  holds it.
- `POST /invitations` and `PUT /members/{user}` refuse `role_id` and `project_id` from here on, until the slices that
  give them a meaning.
- In `blizzard-context`, `bzh:flag-hides-behavior` names this exception: a field that narrows what a request grants is
  refused while its flag is off, not read as absent.
- `admin` cannot be changed, and no other role takes a built-in one's name, freed or not. Nobody adds or takes away a
  verb they do not hold at the tenant.
- Changing a role's verbs ends the streams of everyone who holds it, as every other change to a reach does.

## Acceptance

- An admin creates `gardener` with two verbs, renames it, and adds and removes a verb under `If-Match`; a stale revision
  answers 409. Verify with `blizzard:component-test-scoped`.
- Changing `gardener` changes its holders' next request, and nobody's in another tenant that has one of the same name.
  Verify with `blizzard:component-test-scoped`.
- Editing `admin`, or a verb the caller lacks, is refused. Verify with `blizzard:component-test-scoped`.
- An invitation that names `admin` and a project makes nobody anything, with the flag on and off. Verify with
  `blizzard:component-test-scoped`.
- A released client's `contributor` means that role after it is renamed. Verify with `blizzard:component-test-scoped`.
- With the flag off the two routes answer 404 and the list still answers; the flag registry is in order. Verify with
  `blizzard:component-test-scoped` and `blizzard:flag-lifecycle`.
- The schema, the web client, the clients' bound contract, and the change note are current, and the additions are no
  break. Verify with `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:compat`, and
  `blizzard:change-notes`.
- The amended rule resolves and lints. Verify with `blizzard-context:reference-lint` and
  `blizzard-context:markdown-lint`.
