---
name: runner-sign-in
depends-on:
  - reach-resolution
code:
  - blizzard/src/blizzard/hub/api/idp.py::authorize
  - blizzard/src/blizzard/hub/domain/runners/federation.py::FederationClient
  - blizzard/src/blizzard/runner/auth/validate.py::FederationToken
  - blizzard/src/blizzard/runner/auth/session.py::SessionLength
  - blizzard/src/blizzard/runner/auth/session.py::RunnerSession
---

# Runner sign-in by tenant-wide reach

Signs a person in to a runner or its host only when they hold the tenant-wide view, and tells it their verbs. It
delivers `engineering:runner-sign-in` and the sign-in half of `product:tenant-records` from [reach.md](../spec/reach.md)
§Runner sign-in.

## Change

- The hub mints the federation token only for a member with `fleet:view` at the tenant. Anyone else gets today's refusal
  of an unknown client.
- The token gains `verbs`, and `role` always names a built-in role, so a released runner still reads it.
- The runner keeps the verbs in its session. The session ends after `auth.session_seconds` or 15 minutes, whichever is
  shorter, and signs in again through the hub. The settings page and a change note say so.

## Acceptance

- A member granted only `winter` is refused as an unknown client, for a runner and for a host; a tenant-wide one gets
  their verbs, sorted. Verify with `blizzard:component-test-scoped`.
- A holder of a tenant-defined role gets `role: guest` and their own verbs, and a token without `verbs` still signs in.
  Verify with `blizzard:component-test-scoped`.
- A person who loses their tenant-wide grant is out of the runner's pages once their session ends, at most 15 minutes
  after it began. Verify with `blizzard:service-test-scoped`.
- The change note passes. Verify with `blizzard:change-notes`.
