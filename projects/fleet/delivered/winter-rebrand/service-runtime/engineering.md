# Service runtime engineering requirements

For `epic:winter-rebrand/service-runtime`.

## Classify every executable call (engineering:local-ownership)

For `product:service-commands`, account for every local-only operation, including subprocesses that locate a sibling
executable. Respect `decision:winter-rebrand/service-names` and reserve the launcher and Rust client names.

Acceptance:

- Classify the Python command inventory against the live client inventories. Exercise entry points, local drivers,
  service units and container startup with no legacy executable on the lookup path.
- An offline operation never falls through to another target or starts an extra daemon. A restart leaves one owner per
  configured service instance.

## Migrate the two ends together (engineering:runtime-contracts)

For `product:runtime-settings`, pair producers with consumers across host configuration, service supervision, worker
injection, Rust clients and session storage. Preserve `engineering:identity-boundary`.

Acceptance:

- Check each setting in isolation and in old/new combinations under `decision:winter-rebrand/runtime-names`. Conflicts
  fail before persistent writes or outbound requests. Permissions on migrated credentials never broaden.
- The same saved session, host registration and scoped worker call work across the transition. A rejected lease cannot
  fall back to operator credentials. Renamed wire headers keep their meanings, and servers accept both spellings until
  retirement.
- Worker identity names keep their own boundary under the `WR_` prefix the runner's settings share. No runner setting or
  credential reaches a worker, a check or a takeover, and a worker still cannot set an identity name.

## Bound transitional support (engineering:retirement-evidence)

For `product:retirement-guidance`, compare deprecations with the supported contract baseline under
`engineering:additive-transition`.

Acceptance:

- Every affected released spelling has a documented replacement and a compatibility check. Exercise the new path with
  old spellings absent and the supported old path separately.
- The release passes the existing compatibility gate with no exception. No other removal is bundled into the rename.
