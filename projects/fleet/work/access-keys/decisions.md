# Access keys decisions

## Only people create keys and connections (decision:access-keys/people-create-keys)

**Decider:** product owner

Fleet agents, keys, and connected assistants follow one rule: each does what its role allows, within what its person may
do, so an operator who wants a script to manage roles gives its key `user:manage`. Creating keys and approving
connections stay with a signed-in person, for all three alike. Anyone may make a key for themselves, so no verb holds it
back, and a stolen key of any role could otherwise keep replacing itself after it was ended. The cost is that an agent
setting up a new machine needs a person to create the machine's key.

## One tenant per key (decision:access-keys/one-tenant)

**Decider:** product owner

A key belongs to one tenant, as the roles and automation identities it can act as do, so a leaked key exposes that
tenant and no other. A machine that works in two tenants holds two keys.

## Longest lifetime (decision:access-keys/longest-lifetime)

**Decider:** product owner

A key lives at most a year, and a tenant may set a shorter limit. A year spares the owner of an unattended machine from
replacing keys often, while a forgotten or leaked key still stops working by itself.

## What a key acts as (decision:access-keys/acts-as)

**Decider:** product owner

A key acts as its person within a chosen role, or as an automation identity, from the first version. An outside agent is
the case that most needs a reach of its own, so keys that only ever act as their person would leave it holding a
person's authority.

## Keys land behind one flag (decision:access-keys/flag)

**Decider:** engineering

Keys land behind one feature flag, `access-keys`, scope `hub`, and it turns on once every requirement is met. Without it
a release could let someone create a key before anyone could revoke it or see what it did. While the flag is off, a key
presented to the hub is an unknown credential, so turning it off again also stops every key.
