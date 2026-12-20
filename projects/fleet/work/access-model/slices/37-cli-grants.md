---
name: cli-grants
depends-on:
  - area-grants
  - identity-routes
  - invitation-grants
  - role-moves
code:
  - blizzard/src/blizzard/hub/cli/member.py::member_grant
  - blizzard/src/blizzard/hub/cli/invite.py::invite_create
  - blizzard/src/blizzard/hub/cli/flag_gate.py::hub_flag_command
  - blizzard/projects/hub-cli/src/governance.rs::run
---

# Roles, grants, and identities from the CLI

Adds the role, grant, and identity commands of [surfaces.md](../spec/surfaces.md) §CLI. It delivers
`product:access-from-the-cli`. The new commands and options are behind `project-access`.

## Change

- Both clients gain the `role` and `identity` commands and `invite edit`, and `member list`, `member grant`,
  `member revoke`, and `invite create` take a project.
- A role is named by name or id and is no longer a fixed choice.
- `identity show` lists what acts as it, and `role list` the verbs each role holds.
- With the flag off, each new command says so, and the old ones work as before.

## Acceptance

- An operator creates a role, adds a verb, takes one away, moves everyone off it, and removes it. Verify with
  `fleet-cli:full`.
- An operator grants and revokes a role in one project and in the tenant, and creates, regrants, lists, and removes an
  identity. Verify with `fleet-cli:full`.
- Both clients make the same calls and print the same, with the flag on and off. Verify with `fleet-cli:slice`.
- The CLI contract is current and additive. Verify with `blizzard:cli-contract` and `blizzard:compat`.
