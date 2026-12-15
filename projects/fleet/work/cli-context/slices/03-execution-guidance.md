---
name: execution-guidance
external: github:paul-gross/blizzard#2856
depends-on:
  - context-command
---

# Publish delivery, worker, and runner-host context

Deliver the execution and delivery branches of `product:task-taxonomy` and the remaining role/landing behavior of
`product:factory-operation` through [Markdown sources](../spec.md#markdown-sources). Apply
`engineering:context-example-proof` and `engineering:context-usage-boundary` to keep guidance separate from runtime
data.

## Change

- Add `delivery.md`, `workers.md`, and `runner-hosts.md`; route them from the root and from other included topics where
  their reader's task needs them.
- Explain delivery evidence and landing outcomes, leased-step usage of `winter runner` commands, and the distinction
  between inspecting runner availability and administering the host responsible for execution.
- Teach artifact and prompt interfaces without importing their data into context. Keep restart impact, role authority,
  local/remote targeting, and the CLI-versus-hub version boundary explicit.
- Reuse authoritative Markdown and validate example surfaces according to [packaging](../spec.md#packaging) and
  [command examples](../spec.md#command-examples). Leave existing factory behavior unchanged.

## Acceptance

- `fleet-cli:full` reads all three topics offline through each packaged role and follows each advertised route. A build
  with this guidance but without the work branch still has a complete, valid catalog with no dangling work-topic links.
- `fleet-cli:bootstrap` pins policy/check/mergeability diagnosis, external merge versus graph completion, worker
  assignment versus interactive participation, remote availability versus host-local control, and fleet-wide restart
  impact.
- `fleet-cli:bootstrap` validates delivery, worker and host examples against the named role without running mutations or
  calling a real fleet; concrete deployment identifiers, credentials, and runtime record payloads are absent.
- `fleet-cli:slice` checks existing artifact and prompt contracts; context topics explain their use but do not resolve
  their names or require worker identity.
