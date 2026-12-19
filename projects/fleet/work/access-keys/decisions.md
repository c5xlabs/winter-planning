# Access keys decisions

## Longest lifetime (decision:access-keys/longest-lifetime)

**Decider:** product owner

A key lives at most a year, and a tenant may set a shorter limit. A year spares the owner of an unattended machine from
replacing keys often, while a forgotten or leaked key still stops working by itself.

## What a key acts as (decision:access-keys/acts-as)

**Decider:** product owner

A key acts as its person within a chosen role, or as an automation identity, from the first version. An outside agent is
the case that most needs a reach of its own, so keys that only ever act as their person would leave it holding a
person's authority.
