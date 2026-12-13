# Component version management decisions

## Launcher rollout (decision:component-version-management/launcher-rollout)

**Decider:** engineering

Keep cached-only execution available through permanent offline controls before enabling automatic acquisition, so
scripts can opt out without a second launcher or a temporary feature flag. Treat stricter cache checks and automatic
setup as breaking changes under `engineering:release-versions`, with prior deprecation of linked cache entries and
upgrade instructions for each break.

## Competing defaults (decision:component-version-management/competing-defaults)

**Decider:** product owner

If another command changes a role's default during `use` or `update`, the stale command asks the caller to retry rather
than overwrite the newer choice. Simultaneous first runs use the first saved selection so that they agree on which
release to launch.

## Launcher write boundaries (decision:component-version-management/launcher-effects)

**Decider:** engineering

The modern route may now install an absent release and save a first default before handing off. Keep selection and
handoff preparation read-only, inject user-default writes separately, and extend the installer's cache adapter for
removal so that inspection cannot trigger setup and there is still one owner of each file.

## Coordination across processes (decision:component-version-management/local-commit)

**Decider:** engineering

Publish the cache entry before committing the default, then recheck the selection and entry under local locks. A failed
edit can leave a verified release available for reuse, but cannot select a partial download or hold the user's
configuration lock during a network request.

## Release discovery (decision:component-version-management/release-catalog)

**Decider:** engineering

Read the product repository's paginated GitHub Releases through the existing HTTPS adapter and rank eligible versions
locally. A repository's latest tag need not be its highest stable version for this role and target, especially when hub
and runner share a tag.

## Versionless installation (decision:component-version-management/install-scope)

**Decider:** product owner

`epic:component-version-management` adds `winter install <role>` and `winter install <role> latest`, resolving each
request to an exact release for `epic:component-install` to fetch. This keeps release selection together with the
first-run and update rules that also need it.

## Choosing a version (decision:component-version-management/use-scope)

**Decider:** product owner

`winter use` changes only the user's default for one role. It has no `--local` option, so a personal choice never edits
a project's pin or an inherited `.winterrc`.

## Protected releases (decision:component-version-management/uninstall-protection)

**Decider:** product owner

`winter uninstall` protects both the current selection and the user's default, even when they differ, so removal cannot
silently break offline use. An absent, unprotected release counts as success so cleanup scripts can be repeated.

## Offline controls (decision:component-version-management/offline-controls)

**Decider:** product owner

Either the global `--offline` flag or `WINTER_OFFLINE=1` prevents the launcher from contacting release sources for one
invocation or a whole CI job. Without the flag, an invalid setting stops the command rather than risking an unintended
download.

## What an update changes (decision:component-version-management/update-scope)

**Decider:** product owner

`winter update` upgrades existing user defaults only, so a person can adopt a newer stable release without changing
which version a project requires. `winter install` remains a way to fetch a release without selecting it.

## Remembering the first release (decision:component-version-management/first-run-selection)

**Decider:** product owner and engineering

When `winter <role>` finds no selection, it must save the exact stable version as the user's default before launch so
the next invocation can repeat that choice offline. A failed save stops the launch but keeps the verified download; once
saved, the default survives a launch error or a failing component command.
