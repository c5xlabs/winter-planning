# Access by verb, per area engineering

Engineering for `epic:access-model`.

## Brief requirements

- engineering:one-check — Every act is authorized by one hub check of verb against area, whether it arrives from a
  person's session, an access key, or an agent's credential; no route, CLI command, or board view carries its own role
  logic. Serves `product:verbs` and `product:one-grant-shape`.
- engineering:area-in-the-store — A project's area narrows reads in the hub's store, as the tenant wall does, so no
  query, live stream, or export can return a project its caller holds no grant in. Serves `product:project-areas`.
- engineering:start-time-grant — A session's credential carries the grant settled when it started and keeps it until the
  session ends; the hub re-reads the accountable user's membership and grants only when work starts. Serves
  `product:checked-at-start`.
- engineering:reach-is-the-overlap — For anything acting as an automation identity, the one check allows a verb only
  when the identity's grant and the accountable user's grants both allow it in that area, so no surface computes the
  overlap itself. Serves `product:automation-identities`.
- engineering:reach-last-run-with — The hub records the reach each automation last started with. The start check holds
  the person to that reach, less whatever the identity has since lost, so a person's loss is told apart from an addition
  they never held. Serves `product:checked-at-start`.
- engineering:actors-by-user-id — Every act's record names its person by user id, never by a sign-in handle or a
  placeholder, so an act stays attributed after a rename. Serves `product:acts-by-person`.
- engineering:start-check-warns-first — The start check ships able to only log what it would refuse, as route
  authorization did, so a tenant's unattributed work is found before any of it is stopped. Serves
  `product:checked-at-start` and `product:carry-over`.
