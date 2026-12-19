# Access by verb, per area engineering

Engineering for `epic:access-model`.

## Brief requirements

- engineering:one-check — Every act is authorized by one hub check of verb against area, whether it arrives from a
  person's session, an access key, or an agent's credential; no route, CLI command, or board view carries its own role
  logic. Serves `product:verbs` and `product:one-grant-shape`.
- engineering:area-in-the-store — A project's area narrows reads in the hub's store, as the tenant wall does, so no
  query, live stream, or export can return a project its caller holds no grant in. Today's project filter on streams and
  lists only selects, and does not serve as this boundary. Serves `product:project-areas` and
  `product:no-project-leaks`.
- engineering:start-time-grant — A session's credential carries the grant settled when its step started, or for a
  sentinel its event, and keeps it until that step or event ends; the hub re-reads the accountable user's membership and
  grants at each such start, including before it hands a runner the next step in the reply to the last, and only a
  missing membership stops the start. Serves `product:checked-at-start`.
- engineering:reach-is-the-overlap — For anything acting as an automation identity, the one check allows a verb only
  when the identity's grant and the accountable user's grants both allow it in that area, so no surface computes the
  overlap itself. Serves `product:automation-identities`.
- engineering:runner-sign-in — The hub signs a member in to a runner only when they hold a tenant-wide grant, and tells
  the runner the verbs they hold, not a role's name, since a runner knows only the built-in roles. Serves
  `product:tenant-records` and `product:roles`.
- engineering:role-move-atomic — Moving a role's holders is one transaction over memberships, invitations, identities,
  and keys. Serves `product:role-replacement`.
- engineering:actors-by-user-id — Every act's record names its person by user id, never by a sign-in handle or a
  placeholder, so an act stays attributed after a rename. Serves `product:acts-by-person`.
- engineering:caller-on-spans — A hub request's span carries the kind of caller, the automation identity's name if any,
  the verb checked, and whether it was allowed, all read from the credential the hub checked. A key, connection, or
  agent adds its own kind and id when its epic lands. No span names the person; the hub's own record does.
- engineering:start-check-warns-first — The start check ships able to only log what it would refuse, as route
  authorization did, so a tenant's unattributed work is found before any of it is stopped. Serves
  `product:checked-at-start` and `product:carry-over`.
