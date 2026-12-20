# Access by verb, per area assumptions

## Naming a member one cannot list (assume:grant-by-username)

A project's admin sees only the members their project already has, so we assume they add another of the tenant's members
by typing that person's exact username, and are told "no such member" for anyone else. `product:granting` lets a project
admin make a member a contributor and does not say how they name one.

## Removing an identity in use (assume:identity-in-use)

An operator who removes an automation identity expects to be told what still acts as it, so we assume the removal is
refused, naming each, until those are changed or ended. `product:automation-identities` says an identity can be removed,
and does not say what becomes of what acts as it; `product:roles` refuses the same way for a role.
