# Fleet decisions

## Where mobile investment goes (decision:mobile-path)

**Open.** Whether blizzard invests in the progressive-web-app shell or in native applications (`epic:android`,
`epic:ios`) as its answer to the operator away from a browser; it blocks `epic:pwa`.

## Where each scope of settings lives on the CLI (decision:settings-cli-scopes)

**Decider:** owner

Each scope of settings has its own group, named for who controls it, and all three read and write a key the same way:
`blizzard hub admin settings` holds the hub-wide settings a hub administrator controls, `blizzard hub settings` a
tenant's, controlled by its admins, and `blizzard runner settings` a runner host's, with no tenant layer. The hub-wide
settings sit under `hub admin`, beside the hub administrator's other verbs and their `/api/admin` routes, rather than
inside the tenant's group, so a tenant's group never reaches past its tenant.

## Which client gains new commands (decision:new-client-commands)

**Decider:** product owner

New commands and options go to the Rust clients alone, `winter hub` and `winter runner`. The Python client leaves in
0.9, so a second copy would be written to be deleted. Maintenance of the host itself that exists only in `winter-fleet`
stays there.

## What a credential's value opens with (decision:credential-prefixes)

**Decider:** product owner

An access key opens with `wfk_`, an MCP connection's access and refresh tokens with `wfa_` and `wfr_`, and the token
issued to an agent's work with `wfw_`. Secret scanners are given the prefix, so none of them can change once a
credential has been issued, and one taken from the product's former name would have stayed for good.

## Epics build on parts of one another (decision:epics-build-on-parts)

**Decider:** product owner

`epic:access-keys`, `epic:agent-access`, and `epic:sentinel-agents` build on parts of the access epics before those are
whole. A slice names the parts it needs in its opening, the tracker orders the work, and only what truly needs a whole
epic waits for one. Waiting for whole epics put more than a hundred changes, and flags that may only be retired several
releases later, ahead of the first sentinel. The rule against leaking a project still orders the work: nothing acts with
a reach narrower than the tenant until every read and reordering keeps to a project (`decision:access-model/landing`).
