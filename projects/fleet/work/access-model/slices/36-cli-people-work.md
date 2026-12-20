---
name: cli-people-work
depends-on:
  - chunk-acts
  - adopt-operator-work
  - member-handover
code:
  - blizzard/src/blizzard/hub/cli/member.py::member_revoke
  - blizzard/projects/hub-cli/src/governance.rs::run
---

# Work and its person from the CLI

Gives operators the verbs, acts, and handover commands of [surfaces.md](../spec/surfaces.md) §CLI that need no flag. It
delivers the command-line half of `product:handover`, `product:acts-by-person`, and the verb list of
`product:access-from-the-cli`.

## Change

- `winter hub` and its Click twin gain `verb list`, `chunk acts`, `member work`, `handover`, and `admin carry-over`.
  `member revoke` takes `--hand-to`.
- Each takes `--json`.

## Acceptance

- `verb list` prints every verb with what it allows, and `member work` the counts the hub answers. Verify with
  `blizzard:component-test-scoped` and `fleet-cli:slice`.
- Both clients make the same calls and print the same, each refusal included. Verify with `fleet-cli:slice`.
- A member is removed and their work handed over through the built clients against a real hub. Verify with
  `fleet-cli:full`.
- The CLI contract is current and additive. Verify with `blizzard:cli-contract` and `blizzard:compat`.
