---
name: runner-sign-in
external: github:c5xlabs/winter-fleet#3019
depends-on:
  - reach-resolution
code:
  - blizzard/src/winter_fleet/hub/api/idp.py::authorize
  - blizzard/src/winter_fleet/hub/domain/runners/federation.py::FederationClient
  - blizzard/src/winter_fleet/hub/api/auth.py::HostAuth
---

# The hub's half of a runner's sign-in

The hub signs a person in to a runner or its host only when they hold the tenant-wide view, names their verbs, and
answers later whether that still holds. It delivers `engineering:runner-sign-in` and the sign-in half of
`product:tenant-records` from [reach.md](../spec/reach.md) §Runner sign-in. No runner asks yet.

## Change

- The hub mints the federation token only for a member with `fleet:view` at the tenant. Anyone else gets today's refusal
  of an unknown client.
- The token gains `verbs`, and `role` always names a built-in role, so a released runner still reads it.
- `POST /api/fleet/sign-ins/confirm` tells a runner or a host whether a person may still be signed in there, and with
  which verbs. A refused person and a refused credential are different answers.
- `blizzard-mock`'s hub can confirm a person, refuse the person, refuse the credential, answer late, stay silent, and
  lack the route.

## Acceptance

- A member granted only `winter` is refused as an unknown client, for a runner and for a host; a tenant-wide one gets
  their verbs, sorted. Verify with `blizzard:component-test-scoped`.
- A holder of a tenant-defined role gets `role: guest` and their own verbs. Verify with
  `blizzard:component-test-scoped`.
- The route confirms a tenant-wide member with their current verbs, and answers `sign-in-ended` alike for one whose
  grant is gone, one of another tenant, and an unknown id. Verify with `blizzard:component-test-scoped`.
- A retired runner or host gets 403 there, never `sign-in-ended`, and a revoked token 401. Verify with
  `blizzard:component-test-scoped`.
- A released runner signs a person in with the new token. Verify with `blizzard:compat`.
- The mock hub gives each answer, for a runner and for a host. Verify with `blizzard-mock:unit-test-scoped`.
- The schemas, the web client, the clients' bound contract, and the change note are current. Verify with
  `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, and `blizzard:change-notes`.
