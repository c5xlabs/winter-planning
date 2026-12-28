---
name: cli-grants
external: github:c5xlabs/winter-fleet#3129
depends-on:
  - cli-people-work
  - area-grants
  - roles-and-identities
  - invitation-grants
  - role-moves
code:
  - blizzard/projects/hub-cli/src/governance.rs::run
---

# Grants and invitations from the CLI

Adds the grant and invitation commands of [surfaces.md](../spec/surfaces.md) §CLI, and those that move everyone off a
role. It completes `product:access-from-the-cli`. The new commands and options are behind `project-access`, and are the
native client's alone (`decision:access-model/new-commands`).

## Change

- `winter hub` gains `role move`, `role delete`, and `invite edit`, and `member list`, `member grant`, `member revoke`,
  and `invite create` take a project.
- A role is named by name or id and is no longer a fixed choice.
- `--project` is resolved to the project's id before any call.
- With the flag off, each new command and option says so and exits 1, as the Python client's flagged commands do, and
  the old ones work as before.

## Acceptance

- An operator moves everyone off a role and removes it. Verify with `fleet-cli:full`.
- An operator grants and revokes a role in one project and in the tenant. Verify with `fleet-cli:full`.
- Each command makes the call the spec names, and answers as above with the flag off. Verify with `fleet-cli:slice`.
- The Python client's contract is unchanged, and the change note names the flag. Verify with `blizzard:cli-contract` and
  `blizzard:change-notes`.
- In a tenant with a project whose slug is `tenant`, granting there, by a member's grant or an invitation, grants in
  that project alone. Verify with `fleet-cli:slice`.
