---
name: runner-sign-in
depends-on:
  - reach-resolution
code:
  - blizzard/src/winter_fleet/hub/api/idp.py::authorize
  - blizzard/src/winter_fleet/hub/domain/runners/federation.py::FederationClient
  - blizzard/src/winter_fleet/runner/auth/validate.py::FederationToken
  - blizzard/src/winter_fleet/runner/api/federation.py::HumanLane
  - blizzard/src/winter_fleet/runner/auth/session.py::RunnerSession
---

# Runner sign-in by tenant-wide reach

Signs a person in to a runner or its host only when they hold the tenant-wide view, and tells it their verbs. It
delivers `engineering:runner-sign-in` and the sign-in half of `product:tenant-records` from [reach.md](../spec/reach.md)
§Runner sign-in, with the person confirmed behind the page (`decision:access-model/runner-session`).

## Change

- The hub mints the federation token only for a member with `fleet:view` at the tenant. Anyone else gets today's refusal
  of an unknown client.
- The token gains `verbs`, and `role` always names a built-in role, so a released runner still reads it. The runner's
  own `[auth]` policy still comes before either.
- The runner and its host keep the person's id in the session and ask the hub about them again behind the page, so
  nothing reloads. A refusal ends the person's sessions and live streams there; new verbs take effect at once.
- A hub that cannot be reached leaves a sign-in working for an hour after the last confirmation. One that predates the
  route leaves it as today.
- `auth.session_seconds` keeps its meaning. The settings page and a change note say how soon a lost grant is felt.
- `blizzard-mock`'s hub can confirm, refuse, and stay silent.

## Acceptance

- A member granted only `winter` is refused as an unknown client, for a runner and for a host; a tenant-wide one gets
  their verbs, sorted. Verify with `blizzard:component-test-scoped`.
- A holder of a tenant-defined role gets `role: guest` and their own verbs, and a token without `verbs` still signs in.
  Verify with `blizzard:component-test-scoped`.
- A person who loses their tenant-wide grant is out of the runner's pages, and an open page of theirs stops receiving
  updates, at most 15 minutes after the hub last confirmed them. Verify with `blizzard:service-test-scoped`.
- A person who keeps it works past 15 minutes with an unsaved edit intact, the browser never sent to the hub. Verify
  with `blizzard:ui-scoped`.
- With the hub stopped, pages and streams work until an hour after the last confirmation and then end; with it back in
  time, they go on. A burst of requests asks the hub once. Verify with `blizzard:component-test-scoped`.
- Against a hub without the route, and with a session minted before this, a sign-in lasts as before. Verify with
  `blizzard:component-test-scoped` and `blizzard:compat`.
- The mock hub gives all three answers. Verify with `blizzard-mock:unit-test-scoped`.
- The schemas, the web client, and the clients' bound contract are current. Verify with `blizzard:openapi-drift`,
  `web:client-drift`, and `fleet-cli:slice`.
- A superuser, a user's role, and a default role that the runner's `[auth]` names each still win over the token. Verify
  with `blizzard:unit-test-scoped`.
- The change note passes. Verify with `blizzard:change-notes`.
