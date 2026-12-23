---
name: cli-grants
depends-on:
  - cli-people-work
  - area-grants
  - identity-routes
  - invitation-grants
  - role-moves
code:
  - blizzard/projects/hub-cli/src/governance.rs::run
---

# Roles, grants, and identities from the CLI

Adds the role, grant, and identity commands of [surfaces.md](../spec/surfaces.md) §CLI. It delivers
`product:access-from-the-cli`. The new commands and options are behind `project-access`, and are the native client's
alone (`decision:access-model/new-commands`).

## Change

- `winter hub` gains the `role` and `identity` commands and `invite edit`, and `member list`, `member grant`,
  `member revoke`, and `invite create` take a project.
- A role is named by name or id and is no longer a fixed choice.
- `identity show` lists what acts as it, and `role list` the verbs each role holds.
- `--project` is resolved to the project's id before any call.
- With the flag off, each new command and option says so and exits 1, as the Python client's flagged commands do, and
  the old ones work as before. `role list` and `role show` need no flag, as their routes need none.

## Acceptance

- An operator creates a role, adds a verb, takes one away, moves everyone off it, and removes it. Verify with
  `fleet-cli:full`.
- An operator grants and revokes a role in one project and in the tenant, and creates, regrants, lists, and removes an
  identity. Verify with `fleet-cli:full`.
- Each command makes the call the spec names, and answers as above with the flag off. Verify with `fleet-cli:slice`.
- The Python client's contract is unchanged, and the change note names the flag. Verify with `blizzard:cli-contract` and
  `blizzard:change-notes`.
- In a tenant with a project whose slug is `tenant`, granting there, by a member's grant, an invitation, or an identity,
  grants in that project alone. Verify with `fleet-cli:slice`.
