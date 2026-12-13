# Apply configuration and priority policy

For `epic:rust-hub-cli/settings`.

## Keep scoped changes reversible where supported (product:settings-parity)

Agents can distinguish hub-wide settings, tenant defaults and the ordered urgency policy under
`decision:settings-cli-scopes`.

Acceptance:

- A dry run reports the proposed document changes without persistence. Exported documents round-trip in the supported
  formats; history retains actor, filters and order.
- Hub unset restores the default. A tenant cannot unset `default_urgency`; the command names the need for a live
  replacement and sends no write. Stale writes do not overwrite another edit.
- Moving or retiring an urgency preserves the live order and reports required replacements. Finished chunks retain
  historical urgency.
