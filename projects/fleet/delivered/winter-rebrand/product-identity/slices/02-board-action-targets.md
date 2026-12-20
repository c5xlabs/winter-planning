---
name: board-action-targets
depends-on:
  - epic:winter-rebrand/client-adoption
code:
  - blizzard/src/blizzard/hub/config.py::HubConfig
  - blizzard/src/blizzard/wire/me.py::MeResponse
  - blizzard/src/blizzard/hub/api/me.py::me
  - blizzard/web/projects/hub/src/app/setup/config-cli.model.ts::detailCliCommand
  - blizzard/web/projects/hub/src/app/setup/urgencies/urgency-detail.model.ts::urgencyCliCommand
  - blizzard/web/projects/hub/src/app/setup/urgencies/urgencies.model.ts::URGENCY_LIST_CLI_HINTS
---

# Render board hub commands with an explicit target

Apply the hub rows of the [rendering rules](../spec.md#interfaces) for `product:actionable-guidance` and
`engineering:example-accuracy`: board errors, help, Setup and urgency hints.

## Change

- `GET /api/me` serves the hub's configured `public_url` as an additive `MeResponse` field, null when unset.
- Board error and help actions render `winter hub chunk get <chunk-id> --tenant <tenant-id> --hub-url <hub>` with the
  selected tenant's id. Setup and urgency hints use the registered hub command with the original record slug, required
  operands and scope, plus `--tenant` and `--hub-url`.
- Arguments are quoted for the shown shell and no rendered command carries a credential.
- When `public_url` or the tenant is unknown, the board shows the command as non-copyable text with a `<hub>` or
  `<tenant-id>` placeholder and names the `public_url` setting or the tenant selection that fills it.

## Acceptance

- `blizzard:unit-test-scoped` checks `GET /api/me` with `public_url` set and unset.
- `blizzard:openapi-drift` and `web:client-drift` show the exported API contract and the board's generated client carry
  the new field.
- `web:unit-test-scoped` checks quoting, tenant id, the original record slug, the non-copyable placeholder and named
  setting or selection for each missing target, and that no rendered command contains a credential.
- `blizzard:ui-scoped` checks the rendered target in the packaged hub board.
