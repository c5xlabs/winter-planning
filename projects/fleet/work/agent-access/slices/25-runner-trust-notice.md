---
name: runner-trust-notice
external: github:c5xlabs/winter-fleet#3165
depends-on:
  - acts-on-hub-nodes
  - run-as-cli
code:
  - blizzard/projects/hub-cli/src/registry/issuance.rs::run
  - blizzard/web/projects/hub/src/app/runners/host-verb-bar.ts::HostVerbBar
---

# Say what adding a runner trusts

Tells whoever brings a machine in that it will hold the access of the work it runs. Delivers the notice in
`product:runners-trusted`, which `decision:agent-access/runners-trusted` accepts as the safeguard for now. Spec
[Choosing and showing](../spec.md#choosing-and-showing).

## Change

- `winter hub runner add` and `winter hub runner-host add` print the notice to standard error
  (`decision:new-client-commands`).
- The board's Enroll dialog for a host shows it beside the token.
- While `agent-access` is off none of them say it. The commands ask the hub as `run-as-cli`'s option does.

## Acceptance

- Both commands print it beside the new token, and `--json` output on standard out is unchanged (`fleet-cli:slice`).
- The dialog shows it with the flag on, and not with it off (`web:unit-test-scoped`, `web:story-render`).
