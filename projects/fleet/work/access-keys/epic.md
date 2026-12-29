---
epic: access-keys
external: github:c5xlabs/winter-fleet#3135
refinement: final
status: in-progress
---

# Access keys

A standalone epic; its requirements are inline below.

## The problem

`persona:harness-engineer` has a script on a build machine that should read the fleet's queue, and an assistant in a
hosted workspace that should keep an eye on it. The only way either can reach the hub is through a person's browser
sign-in. The session it leaves behind lapses when nobody uses it, so the script stops working over a quiet weekend. It
also carries everything that person may do, in every tenant they belong to, and the hub records whatever is done with it
as though the person had done it by hand.

So the choice today is between an automation that keeps breaking and a machine that holds its owner's whole authority.
Neither is a fair price for reading a queue.

## The outcome

A person creates a named key for one machine, script, or agent, and decides what it may do before it leaves their hands.
The key acts as that person within a role they choose, or as an automation identity such as `grok-bot`, reaching only
what the identity's grant allows (`decision:access-keys/acts-as`). It works without a browser and goes on working until
it expires or someone revokes it.

Nobody has to copy the key across. A new machine can show a short code, and the person types it into the hub from their
laptop or phone, says what the machine may have, and approves; the machine does the rest.

When something looks wrong, the operator sees which key did it and ends that one key, and every other machine carries
on. A person still stands behind each key: it reaches no further than they do, and it stops working when they leave the
tenant.

## What this epic is not

- A credential for the fleet's own work. An agent the fleet runs gets one that ends with its work
  (`product:agent-access/scoped-credential`).
- A replacement for signing in. A person at their own machine still signs in through the browser, and pasting a code
  back into the terminal still works.

## Left for later

- Connecting an outside agent by approving it in the browser, with no key to copy, is `epic:mcp-server`.

## Depends on

- `epic:access-model`, for the roles, areas, and automation identities a key is limited by.

## Requirements

### A named key for each use (product:named-keys)

A person creates a key under a name that says where it is used, such as `build-box`, and the CLI works with it where no
browser is available.

Acceptance:

- A person installs a key on a machine with no browser, and the CLI there reads the queue without a sign-in.
- On a hub with sign-in turned off, the board and the CLI say that keys need sign-in.
- The key's value is shown once, when it is created, and never again.

### A key acts as its person or as an identity (product:key-acts-as)

Whoever creates a key chooses whether it acts as them, within a role and area they pick, or as an automation identity
(`product:access-model/automation-identities`). A key belongs to one tenant and reaches nothing in another, whatever its
person holds there (`decision:access-keys/one-tenant`). The choice is shown with the key and does not change afterwards,
except that a key moves with everything else on its role when that role is replaced
(`product:access-model/role-replacement`).

Acceptance:

- A tenant admin creates a key that acts as them, limited to `guest` in `winter`. It reads `winter`, is refused any
  change there, and does not see `blizzard`.
- A tenant admin's key for `grok-bot`, an identity holding `guest` in `winter`, reaches exactly what that identity
  reaches.
- Narrowing `grok-bot`'s grant narrows what its keys may do from their next call.
- A person who belongs to two tenants makes a key in one, and a call it makes to the other is refused.

### Never above the person who made it (product:key-bounded-by-person)

A key answers to the person who created it and never does more than they could. This is judged on every call, not only
when the key is created, so a key loses what its person loses. A key for an automation identity does only what both the
identity and its person may do (`decision:access-model/both-allow`), so adding to the identity never stops the key, and
never gives it something its person lacks.

Acceptance:

- A contributor's attempt to create a key for an identity holding `admin` is refused.
- After a verb its person lacks is added to an identity, that person's key for it keeps working, and is refused that
  verb.
- When a member is removed from the tenant, their keys there are revoked, and the next call made with one is refused.
- A person who is removed and later invited back finds their old keys still revoked, and creates new ones.

### Only a signed-in person creates a key (product:people-create-keys)

A key does whatever its role allows, managing members, roles, and automation identities included when it holds
`user:manage`, and never changes its own grant. The one thing closed to it, whatever its role, is creating another key
or approving a connection (`product:mcp-server/people-approve-connections`): those take a person signed in as
themselves, so ending a leaked key ends it, and its expiry date means something
(`decision:access-keys/people-create-keys`).

Acceptance:

- A key holding `admin` makes a member a contributor, and is refused when it tries to create another key.
- A key holding `contributor` is refused when it tries to change a member's role.

### Every key expires (product:key-expiry)

A key carries an expiry date from the day it is created, at most a year away (`decision:access-keys/longest-lifetime`),
and its person can replace it without a gap in the work that uses it. One created without a date lasts 90 days, or as
long as the tenant allows if that is shorter. For its last two weeks a key shows as expiring soon wherever keys are
listed, so its person can replace it before the work that uses it stops.

Acceptance:

- A person asking for a key that lasts longer than a year, or than their tenant allows, is told the longest they may
  have.
- A key created without naming a date expires 90 days later.
- A key ten days from its expiry shows as expiring soon on the board and in the CLI's list.
- A key is refused after its expiry date, and the CLI says that it expired.
- A person creates a replacement and moves a machine to it while the old key still works.

### Keys can be seen and ended (product:key-oversight)

A person sees their own keys, and a tenant's admins see every key that reaches their tenant: its name, what it acts as,
who made it, when it expires, and when it was last used. Either can revoke one.

Acceptance:

- An admin finds a key nobody has used for a month and revokes it, and its next call is refused.
- Revoking one key leaves every other key and session working.

### Keys are managed on the board and from the CLI (product:manage-keys)

A person creates, lists, and revokes their own keys in their account settings on the board, or from the CLI, and a
tenant's admins find every key in the tenant beside its members and roles. The CLI also installs a key on the machine it
runs on, one for each tenant, so the commands that follow there use it.

A command, or everything a script runs, can name the key it uses, and then it uses that key or fails. With none named, a
person signed in on that machine is used before the key. The CLI says so when a key is installed, and shows at any time
who it is acting as.

Acceptance:

- A person creates a key in their account settings, choosing its name, what it acts as, and when it expires, and revokes
  it from the same place.
- A person creates, lists, and revokes their keys from the CLI.
- A person installs a key on a machine, and the next command there works without a sign-in.
- A person installs a key that holds `runner:add` on a new machine, and the machine joins the fleet as a runner host
  without a sign-in.
- A person signed in on their laptop installs a `guest` key for an assistant, and is told that commands will use their
  sign-in unless the key is named. The assistant's commands name it, and are refused a change.
- A machine holds a key in each of two tenants, and each command uses the key of the tenant it names. One that names
  neither is told to choose.
- An admin sees and revokes another member's key from the tenant's settings, and a contributor cannot see it.

### A machine is approved with a code (product:approve-by-code)

A machine with no browser can ask for access by showing a short code, such as `MFHE-349A`, and the address to enter it
at. A person signed in to the hub on any other device, a phone included, enters the code, sees which machine is asking,
and chooses what it gets: a sign-in as themselves, or a key whose tenant, name, reach, and expiry they set there. The
machine receives it without anything being copied back. A code works once and lasts ten minutes, and the page tells the
person to approve only a code they asked for themselves, since anyone can send them one of their own.

Acceptance:

- On a machine with no browser a person starts a sign-in, enters its code on their phone, and approves it as themselves,
  and the next command there works.
- A person approves a code with a key limited to `guest` in `winter`, and that machine reads `winter` and nothing else.
- The page names the machine and when it asked, and neither choice is made in advance.
- A denied, used, or expired code gives the machine nothing, and the machine says which happened.
- A key can still be installed by pasting it, where nobody is there to approve a code.

### Acts name the key (product:acts-name-the-key)

What is done with a key is recorded under the key's name, the identity it acted as if any, and the person it answers to,
so the operator can tell an assistant's act from the person's own.

Acceptance:

- A chunk requeued through `grok-bot`'s key shows the identity, the key, and the person behind it.
- A chunk the same person requeues from the board shows only the person.
