---
name: runner-trust-notice
depends-on:
  - acts-on-hub-nodes
code:
  - blizzard/src/blizzard/hub/cli/runner.py::runner_add
  - blizzard/src/blizzard/hub/cli/runner_host.py::host_add
  - blizzard/web/projects/hub/src/app/runners/host-verb-bar.ts::HostVerbBar
---

# Say what adding a runner trusts

Tells whoever brings a machine in that it will hold the access of the work it runs. Delivers the notice in
`product:runners-trusted`, which `decision:agent-access/runners-trusted` accepts as the safeguard for now. Spec
[Choosing and showing](../spec.md#choosing-and-showing).

## Change

- `winter hub runner add` and `winter hub runner-host add` print the notice to standard error, in both CLIs.
- The board's Enroll dialog for a host shows it beside the token.
- While `agent-access` is off none of them say it.

## Acceptance

- Both commands print it beside the new token, and `--json` output on standard out is unchanged
  (`blizzard:component-test-scoped`, `fleet-cli:slice`).
- The dialog shows it with the flag on, and not with it off (`web:unit-test-scoped`, `web:story-render`).
