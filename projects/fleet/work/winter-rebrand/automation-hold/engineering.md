# Automation hold engineering requirements

For `epic:winter-rebrand/automation-hold`.

## Separate templates from issued work (engineering:instruction-inventory)

For `product:outstanding-assignments`, distinguish editable producers from immutable graph versions and the work still
bound to them. Include harness-spawned processes when classifying live and local-only calls for
`product:winter-rebrand/client-adoption/worker-entry`.

Acceptance:

- A fixture with an old graph still in use and a new default identifies the old reference even after the source template
  changes. Uninspectable references are reported as unresolved.
- Evaluate the next transition under inherited and overridden migration policy, including explicit migration intent. A
  producer rollback cannot remove access to a client required by a pending transition or retained session.
- Updating producers does not edit a minted graph or issue a second lease. Repeating the inventory has no effects.

## Drain automatic writers (engineering:writer-hold)

For `product:automation-hold`, close admission to background passes before waiting for active turns. Apply the same
boundary before boot recovery in both the prior and replacement hub.

Acceptance:

- A due cadence, a manual sweep request and pending delivery remain idle under the hold across restart. No background
  writes occur between acknowledgement and explicit release.
- An active turn delays acknowledgement. A lost reply, ambiguous turn, unreadable hold or restart that leaves no running
  task never counts as clearance.
