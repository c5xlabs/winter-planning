---
name: runner-sessions
external: github:c5xlabs/winter-fleet#3020
depends-on:
  - runner-sign-in
code:
  - blizzard/src/winter_fleet/runner/auth/validate.py::FederationToken
  - blizzard/src/winter_fleet/runner/api/federation.py::HostSignInClient
  - blizzard/src/winter_fleet/runner/api/federation.py::HumanLane
  - blizzard/src/winter_fleet/runner/auth/session.py::RunnerSession
  - blizzard/src/winter_fleet/runner/api/events.py
  - blizzard/src/winter_fleet/runner/store/schema.py
---

# A runner checks its signed-in people again

Checks each person signed in to a runner's pages with the hub again, behind the page, so a lost grant is felt there
without anyone signing in more often. It delivers `decision:access-model/runner-session` and the runner's half of
`engineering:runner-sign-in` from [reach.md](../spec/reach.md) §Runner sign-in.

## Change

- The session keeps the person's id, and the runner uses the token's verbs when it has them. Its own `[auth]` policy
  still comes before either.
- The host asks the hub about each person again by the times in the spec, and nothing reloads. A refusal ends the
  person's sessions and live streams there; new verbs take effect at once. A refused runner or host credential ends
  everyone's.
- The host's store holds each person's last confirmation and refusal, in a new table, so a restart forgets neither.
- A registered host reads sessions while the hub is unreachable, and before its first answer after a restart, once its
  identity is recorded. Today it reads none unless its latest report was answered. A new sign-in still waits for the
  hub, and a host that the hub refuses still reads none.
- An ask without an answer is not repeated for 30 seconds, and later ones in the same outage hold up no request. The
  runner's ask whether its hub has sign-in at all stays as it is, and until that is answered sign-in counts as on.
- `auth.session_seconds` keeps its meaning and its default. The settings page, `human-auth.md` (§A host as a sign-in
  client says that no session is read while the hub is unreachable, and §While the hub cannot answer that any session
  that still verifies is served), and a change note say how soon a lost grant is felt: within 15 minutes while the hub
  answers, up to an hour while it cannot be reached, and at its expiry for a session from before the upgrade.

## Acceptance

- While the hub answers, a person who loses their tenant-wide grant is out of the runner's pages, and an open page of
  theirs stops receiving updates, at most 15 minutes after the hub last confirmed them. Verify with
  `blizzard:service-test-scoped`.
- A person who keeps it works past 15 minutes with an unsaved edit intact, the browser never sent to the hub. Verify
  with `blizzard:ui-scoped`.
- With the hub stopped and the host's reports failing, pages and streams work until an hour after the last confirmation
  and then stop, on a registered host and on an unregistered one; with the hub back in time, they go on. Verify with
  `blizzard:component-test-scoped`.
- After a restart with the hub stopped, a confirmed person still works for the rest of their hour, and a refused one and
  one with no recorded confirmation are not served. Verify with `blizzard:component-test-scoped`.
- A refused person's old cookie stays refused after they are granted again, and a new sign-in works. Verify with
  `blizzard:component-test-scoped`.
- A retired runner's or host's sessions end at the next ask, with no grace. Verify with
  `blizzard:component-test-scoped`.
- A burst of requests asks the hub once. Against a hub that stops answering while the runner runs, one ask's timeout is
  waited for and every later request in the outage is answered at once. Verify with `blizzard:component-test-scoped`.
- Against a hub without the route, with a token without `verbs`, and with a session minted before this, a sign-in lasts
  as before. Verify with `blizzard:component-test-scoped` and `blizzard:compat`.
- A superuser, a user's role, and a default role that the runner's `[auth]` names each still win over the token and over
  a later answer. Verify with `blizzard:unit-test-scoped`.
- The change note passes, and every reference in the docs resolves. Verify with `blizzard:change-notes` and
  `blizzard:docs-references`.
