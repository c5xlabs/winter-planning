---
name: runner-init-key
external: github:c5xlabs/winter-fleet#3155
depends-on:
  - cli-install-key
code:
  - blizzard/src/winter_fleet/runner/cli/runtime.py::InitCollaborators.join_with
  - blizzard/src/winter_fleet/runner/cli/runtime.py::init
  - blizzard/src/winter_fleet/foundation/setting_names.py::RUNNER_SETTINGS
---

# Add a host with an installed key

Lets `winter-fleet runner init` add its host under an installed key, so a machine with no browser can join the fleet
([Which credential a command uses](../spec.md#which-credential-a-command-uses)). Delivers the runner-host part of
`product:manage-keys`.

## Change

- `runner init` chooses its operator credential as a hub command does: the key `WH_KEY` names, the session, or the
  installed key of the tenant `--tenant` names. It gains a reader of `keys.json`, and nothing in Python writes that
  file.
- The hub judges the key as it does any caller, so adding a host needs a key that holds `runner:add` across the tenant.
- A host that already holds a token keeps it, and no key is stored in the host's files. Its runners are added with the
  host's own token, as today.

## Acceptance

- With only a key that holds `runner:add` installed, `runner init` adds the host and its runner, and the act names the
  key (`blizzard:service-test-scoped`).
- A key without the verb is refused with the verb named, and no host is added (`blizzard:component-test-scoped`).
- With a session and a key both stored, the session is used, and `WH_KEY` uses the key or fails
  (`blizzard:component-test-scoped`).
- With keys in two tenants and none named, it exits 2 and lists them before any request
  (`blizzard:component-test-scoped`).
- With no key installed it behaves as it does today (`blizzard:component-test-scoped`, `blizzard:cli-contract`).
- The reader finds what `winter hub key install` wrote (`blizzard:service-test-scoped`).
- The change note names the flag (`blizzard:change-notes`).
