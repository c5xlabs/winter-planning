---
name: runner-init-key
depends-on:
  - cli-credential-order
code:
  - blizzard/src/blizzard/runner/cli/runtime.py::InitCollaborators.join_with
  - blizzard/src/blizzard/runner/cli/runtime.py::init
---

# Add a host with an installed key

Lets `blizzard runner init` add its host and runners under an installed key, so a machine with no browser can join the
fleet ([Which credential a command uses](../spec.md#which-credential-a-command-uses)). Delivers the runner-host part of
`product:manage-keys`.

## Change

- `runner init` chooses its operator credential as a hub command does: the key `BZ_HUB_KEY` names, the session, or the
  installed key of the tenant `--tenant` names.
- The hub judges the key as it does any caller, so adding a host needs a key that holds `runner:add` across the tenant.
- A host that already holds a token keeps it, and no key is stored in the host's files.

## Acceptance

- With only a key that holds `runner:add` installed, `runner init` adds the host and its runner, and the act names the
  key (`blizzard:service-test-scoped`).
- A key without the verb is refused with the verb named, and no host is added (`blizzard:component-test-scoped`).
- With a session and a key both stored, the session is used, and `BZ_HUB_KEY` uses the key or fails
  (`blizzard:component-test-scoped`).
- With keys in two tenants and none named, it exits 2 and lists them before any request
  (`blizzard:component-test-scoped`).
- With no key installed it behaves as it does today (`blizzard:component-test-scoped`, `blizzard:cli-contract`).
