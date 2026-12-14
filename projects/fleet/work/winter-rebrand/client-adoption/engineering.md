# Client adoption engineering requirements

For `epic:winter-rebrand/client-adoption`.

## Exercise the effective client (engineering:role-selection)

Prove `product:stable-agent-commands` and `product:worker-entry` using the environment supplied to the actual caller,
including a non-interactive hook. Apply `decision:winter-rebrand/client-first` without requiring a Fleet release-source
override.

Acceptance:

- Exercise each mixed Python/Rust role pairing and both Rust roles against unchanged service contracts. Check command
  arguments, standard streams, exit status, effective principal and durable effects.
- The worker's injected credentials and trace parent survive the switch. Ordinary calls cannot disclose tokens. A
  missing role or refused mutation never causes a retry through another client.
- Verify fresh, resumed and non-interactive invocations. Preserve hook failure semantics under
  `product:fleet-cli-parity/agent-results`, and fail the adoption check on a missing hook receipt even when the step
  succeeds.
- Compare the launcher and component target before selection. A matching version with the wrong target fails. On an
  already initialized host, verify receipt from the effective hook files, including unbundled settings.

## Separate templates from issued work (engineering:instruction-inventory)

For `product:outstanding-assignments`, distinguish editable producers from immutable graph versions and the work still
bound to them. Include harness-spawned processes when classifying live and local-only calls for `product:worker-entry`.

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

## Freeze the Python clients (engineering:python-client-freeze)

For `product:python-client-deprecation`, stop extending the Python live clients once they are deprecated, so their
removal carries nothing added after the switch.

Acceptance:

- Classify each Python command as live client or local maintenance against `tests/fleet-cli/inventory.py`. Only live
  client commands are deprecated.
- The deprecating change is the last to touch a live client command in `contracts/cli/`. New commands, options and
  behavior land in the Rust clients alone.
- The parity checks against the Python clients keep running until the removal for every command whose Rust behavior has
  not since changed.
