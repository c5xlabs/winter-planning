---
name: roles-and-identities
external: github:c5xlabs/winter-fleet#3098
depends-on:
  - config-apply-verbs
  - grant-rules
  - narrowed-stream
  - chunk-acts
code:
  - blizzard/projects/hub-cli/src/governance.rs::run
---

# Roles and automation identities

Adds the routes and commands that create and change a role and an automation identity, a named holder of one role in one
area, and declares the epic's flag. It delivers `product:roles`, `product:automation-identities`, and
`product:one-grant-shape` through the API, and their part of `product:access-from-the-cli`, from
[surfaces.md](../spec/surfaces.md) §HTTP and §CLI, [reach.md](../spec/reach.md) §Granting, and
[store.md](../spec/store.md) §Tables. What changes one is behind `project-access` (`decision:access-model/landing`).
What acts as an identity comes with `epic:access-keys`, `epic:mcp-server`, `epic:agent-access`, and
`epic:sentinel-agents`.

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
- A revision adds `automation_identities`. An identity can be created, renamed, regranted, moved to another area, and
  removed.
- Its grant reads as a member's does: a role and an area.
- Each change takes `user:manage` in the areas it touches and every verb of the role there, for the grant it has and the
  one it would get.
- Removing one that something still acts as is refused, naming each user (`assume:identity-in-use`). Each later epic
  adds its own kind to that list.
- Every act on a role or an identity is recorded, in the transaction that makes it.
- `winter hub` gains `role list`, `show`, `create`, and `edit`, and `identity list`, `show`, `create`, `edit`, and
  `delete`, listed among the commands only the native client has. A role is named by name or id, and `--project` is
  resolved to the project's id before any call. `role list` gives the verbs each role holds, and `identity show` what
  acts as it. `role list` and `role show` need no flag; with it off the others say so and exit 1.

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
- The amended rule resolves and lints. Verify with `blizzard-context:reference-lint` and
  `blizzard-context:markdown-lint`.
- `blizzard`'s admin creates `blizzard-gardener` as `contributor` there, narrows it, and removes it; a contributor is
  refused creating or changing one that holds `admin`. Verify with `blizzard:component-test-scoped`.
- A project's manager lists only that project's identities, and `usable` says whether the caller may set something to
  act as each. Verify with `blizzard:component-test-scoped`.
- A use registered by a test refuses the removal and is named. Verify with `blizzard:component-test-scoped`.
- The store contract is current. Verify with `blizzard:store-contract`.
- Each of these acts names the record as it was then and the person. Verify with `blizzard:component-test-scoped`.
- An operator creates a role, adds a verb and takes one away, and creates, regrants, lists, and removes an identity that
  holds it in one project. Verify with `fleet-cli:full`.
- Each command makes the call the spec names, and answers as above with the flag off. Verify with `fleet-cli:slice`.
- In a tenant with a project whose slug is `tenant`, an identity created there is granted in that project alone. Verify
  with `fleet-cli:slice`.
- The Python client's contract is unchanged. Verify with `blizzard:cli-contract`.
- The schema, the web client, the clients' bound contract, and the change note are current, and the additions are no
  break. Verify with `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:compat`, and
  `blizzard:change-notes`.

## Out of scope

- A member's grant in a project, an invitation's role and project, and moving everyone off a role: `area-grants`,
  `invitation-grants`, and `role-moves`, with their commands in `cli-grants`.
