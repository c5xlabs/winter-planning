---
name: cli-people-work
external: github:c5xlabs/winter-fleet#3124
depends-on:
  - chunk-acts
  - adopt-operator-work
  - awaiting-person
  - member-handover
code:
  - blizzard/tests/fleet-cli/inventory.py
  - blizzard/projects/hub-cli/src/governance.rs::run
---

# Work and its person from the CLI

Gives operators the verbs, acts, and handover commands of [surfaces.md](../spec/surfaces.md) §CLI that need no flag. It
delivers the command-line half of `product:handover`, `product:acts-by-person`, and the verb list of
`product:access-from-the-cli`.

The commands are the native client's alone (`decision:access-model/new-commands`).

## Change

- The parity suite gains a list of the commands and options only the native client has, each with its reason. It skips
  the comparison with the Python client for those and for nothing else, and still requires their help, refusals, and
  requests. The native client's command contract gains the drift and compatibility checks the Python one has.
- `winter hub` gains `verb list`, `chunk acts`, `member work`, `handover`, and `admin carry-over`. `member revoke` takes
  `--hand-to`, and `chunk list` takes `--awaiting-person`.
- Each takes `--json`.

## Acceptance

- `verb list` prints every verb with what it allows, and `member work` the counts the hub answers. Verify with
  `blizzard:component-test-scoped` and `fleet-cli:slice`.
- A native command missing from both the Python client and the list fails the suite, and so does a listed one that the
  Python client has. Verify with `fleet-cli:slice`.
- Each command makes the call the spec names and prints each refusal. Verify with `fleet-cli:slice`.
- A member is removed and their work handed over through the built clients against a real hub. Verify with
  `fleet-cli:full`.
- The Python client's contract is unchanged, and the change note says where the new commands are. Verify with
  `blizzard:cli-contract` and `blizzard:change-notes`.
