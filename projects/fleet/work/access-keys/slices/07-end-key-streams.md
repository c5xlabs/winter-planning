---
name: end-key-streams
external: github:c5xlabs/winter-fleet#3154
depends-on:
  - key-routes
code:
  - blizzard/src/winter_fleet/hub/api/events.py::events_stream
  - blizzard/src/winter_fleet/foundation/events/broker.py::EventBroker.end_session
---

# Event streams end with their key

Closes every event stream a key opened when the key is revoked or expires
([Presenting a key](../spec.md#presenting-a-key)). Delivers `engineering:key-ends-streams`.

## Change

- A stream opened with a key registers under the key's id.
- Revoking the key ends its streams after the commit, and a timer ends each at `expires_at`.
- The key is read again after the stream registers and before its first frame.

## Acceptance

- Revoking a key ends its stream and leaves the same person's session stream and other keys' streams open
  (`blizzard:component-test-scoped`).
- A stream ends when the injected clock passes `expires_at` (`blizzard:component-test-scoped`).
- A revocation between admission and registration ends the stream before any frame (`blizzard:component-test-scoped`).
