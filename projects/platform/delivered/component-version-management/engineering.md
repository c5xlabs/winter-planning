# Component version management engineering requirements

For `epic:component-version-management`.

## What already holds

- **The launcher resolves exact versions per role.** Reuse its precedence, source paths, validation and distinction
  between absent and invalid configuration. A pin can hide a user default. (`decision:launcher-shim/version-scope`,
  `winter/crates/platform/src/selection.rs`)
- **A valid manifest alone does not prove the executable exists.** Dispatch currently leaves that check to process
  replacement. A path query cannot start a program to find out. (`winter/crates/platform/src/dispatch.rs`)
- **The installer owns exact release acquisition.** Its contract covers checksums, extraction, manifest validation,
  interrupted installs and publication under a per-target lock. This epic consumes that contract.
  (`engineering:component-install/verified-install`, `engineering:component-install/installed-manifest`)
- **The launcher hands off the process.** The binary captures host inputs and writes replies. A successful handoff never
  returns to the launcher. (`product:launcher-shim/preserve-invocation`, `winter/context/architecture/structure.md`)

## Shared resolution and inspection (engineering:selection-view)

Use the dispatch resolver for the effective selection and its existing user-file reader for the independent default.
Read each selection file at most once per view, including errors, so an edit cannot supply two different defaults to one
report. Serves `product:component-inventory`, `product:current-component`, `product:component-path`,
`product:versionless-install`, `product:component-default`, `product:component-update` and
`product:remove-component-version`.

Acceptance:

- Given a pin, differing ancestor values and a masked default, dispatch, `current` and `list` agree on the winner and
  source. The default remains independently visible and protected.
- A malformed file reached by the resolver never causes discovery. A malformed default hidden by a pin does not prevent
  ordinary pinned dispatch; an operation needing both values refuses to mutate on an unreadable input.
- Reading local state creates no directories, lock files or defaults, even against empty XDG roots. Inspection never
  calls the installer or the process port.

## Complete release discovery (engineering:catalog-completeness)

Resolve every stable request from a complete, bounded enumeration for the requested executable and build target under
`decision:component-version-management/release-catalog`. Serves `product:versionless-install`,
`product:component-inventory`, `product:first-run-install`, `product:component-default` and `product:component-update`.

Acceptance:

- The same fixture in different page and release orders gives the same maximum and inventory. Cover `1.9.0` versus
  `1.10.0`, numbers wider than 64 bits, prerelease tags, draft releases, another target and a Fleet tag missing one
  role.
- A published archive without a checksum cannot trigger a silent downgrade. The exact install fails verification or
  acquisition rather than trying a lower version.
- A partial, malformed, rate-limited or over-limit traversal returns no usable catalog. No installation or default write
  may use its results. An empty successful traversal is distinguishable from an error.
- Discovery uses the installer's API trust, token, proxy, redirect and timeout rules. Only discovery can query the
  releases collection; exact fetching retains its conditional tag lookup. A listing requests no archive or checksum.
- Every page uses the role's official repository, even when the matching rehearsal variable is valid or malformed. No
  fork can supply an available version, latest candidate or update through discovery.

## Exact acquisition and offline isolation (engineering:release-access)

All acquisition routes pass an exact `Version` to the same verified installer. Under
`decision:component-version-management/offline-controls`, an offline route has no live release client, including on a
cache miss. Serves `product:offline-components`, `product:versionless-install`, `product:first-run-install`,
`product:one-off-version`, `product:component-default` and `product:component-update`.

Acceptance:

- The flag alone, environment alone and both together produce zero launcher DNS, proxy, API and asset requests. A
  rejected setting cannot start a request. Offline failure neither stages a download nor writes an implicit default.
- Dispatch of a cached selection, local inspection and a cached exact `run` make no release request even online. A
  cached exact `use` can change the default offline.
- Only an absent entry permits acquisition. A bad manifest, incompatible handoff or unusable executable never triggers
  replacement, another version, a PATH lookup or Python forwarding.
- Explicit install never writes a selection. No-argument install still aggregates selected roles independently and never
  resolves an unselected role to latest.
- Choose the repository and cache home together from the original command before resolving a version. Only a literal
  exact install invokes the installer's rehearsal resolver. A malformed matching override fails before cache access,
  even offline. Offline rehearsal preserves the source notice and cache isolation without constructing a live client.
- Given different official and fork builds of the same release, only the configured cache home is visible to management
  and dispatch. Neither a resolved exact version nor an explicit `run` or `use` redirects acquisition to a fork.
- Offline recovery preserves the installer's cache-aware command. Only the hint renderer checks for a matching override
  key on an ordinary miss. Its presence, even with an empty value, requires removing it for that retry.
- Preserve a committed fetch's sync warning through implicit acquisition, including a later hold or default failure. The
  warning alone never fails the operation, starts another fetch or suppresses another diagnostic.

## Executable identity and handoff (engineering:checked-handoff)

One read-only check binds a validated manifest to an executable on the current machine before reporting an entry as
installed, returning a path, publishing a default or replacing the process. Serves `product:component-path`,
`product:component-inventory`, `product:current-component`, `product:one-off-version`, `product:versionless-install`,
`product:first-run-install`, `product:component-default` and `product:component-update`.

Acceptance:

- A missing, non-regular or non-executable file, or a symlink at any step below the cache root, produces no success row,
  path, new default or process request. A staged entry with such a fault is never published. Validation never runs the
  binary.
- `which` and the process port receive byte-identical absolute paths for the same entry, including a non-UTF-8 cache
  home. A failed `which` has empty stdout.
- Direct and one-off dispatch preserve the shim's argument bytes, invocation name, working directory, standard streams,
  process identity, exit and signal behaviour. No setup descriptor survives replacement.
- A one-off run reads no selection file and never sets a default. A failed replacement cannot lead to a second attempt.

## Atomic user defaults (engineering:default-publication)

Publish only the requested role's exact default or its removal as a single local commit under
`decision:component-version-management/local-commit`. Serves `product:component-default`, `product:first-run-install`
and `product:component-update`.

Acceptance:

- Readers see a complete old or new configuration during concurrent edits and after process interruption. A failed
  pre-commit write leaves the original bytes intact. Never rewrite a malformed file or follow a redirected write.
- Preserve unrelated keys, comments outside the edited key and other roles across table, dotted-key and inline-table
  forms. New files are private. An unchanged value does not replace the file.
- Two simultaneous first runs offered different latest releases converge on the first saved selection. Concurrent edits
  to different roles both survive. A competing same-role edit during a fetch cannot be silently overwritten.
- Failure before the publication rename keeps the old default. Failure to sync the parent after rename reports the
  committed change and uncertain durability without rolling back or claiming that the previous default still applies.
- No user configuration lock spans discovery, download or component execution. A process killed while holding a lock
  cannot block later commands. A failed save never removes a verified entry or starts the component.

## Protected removal (engineering:cache-retirement)

Serialize removal with publication, final launch preparation and default commits for the same entry. Recheck both
protections before making that entry unreachable. Serves `product:remove-component-version` and
`product:one-off-version`.

Acceptance:

- With a pin and a differing default, either protected release survives removal. An unreadable protection file or failed
  lock acquisition leaves the entire entry intact.
- An interrupted removal exposes either the whole entry or no entry; a subsequent operation can reclaim detached data. A
  second removal of an absent, unprotected entry does not create an entry.
- A race with a default change cannot leave a new default pointing at a release that removal just deleted. A concurrent
  launch sees a complete entry or a controlled failure. Each local lock attempt times out after 300 s.
- Removal touches neither another target nor a path reached through a symlink. A decoy outside the cache survives linked
  parents, a linked target and links inside a removed tree.

## Independent updates (engineering:role-updates)

Compare the latest stable candidate with the exact user default and condition each role's commit on that baseline.
Serves `product:component-update`.

Acceptance:

- A pin never supplies the comparison baseline. A newer stable core wins over an older core; a stable release also wins
  over its own release candidate. A higher-core prerelease default is never downgraded.
- `--check` performs metadata reads only, including when the latest stable version is lower than the default. An
  unconfigured role causes no discovery.
- An update over all roles uses the defaults observed at its start. An edit to a later role while an earlier one
  downloads cannot be overwritten. A failed fetch, concurrent edit or lock timeout for one role leaves successful
  commits to other roles intact.

## Isolated verification (engineering:version-fixtures)

Extend `engineering:component-install/fixture-release-source` with paginated metadata, deterministic barriers around
publication and removal, and isolated XDG homes. Verification must not use published releases, real user state or a real
component.

Acceptance:

- Pure ranking, parsing and protection cases run as `winter:unit-test`. Facade doubles reject unexpected reads, writes,
  source calls and replacements under `winter:component-test`.
- The fixture can serve different release pages per repository and distinguish official and fork executables with
  identical role, version and target. The request log identifies which repository supplied each response.
- `winter:service-test` exercises the built launcher against loopback fixtures and regular-file component stand-ins,
  including competing processes, interruption, request counts, raw streams, exit codes and legacy routing. Missing
  selection and missing release regressions run offline. Online tests set both release endpoints inside the fixture.
- A blocked download for one role permits a second process to change a different default. Pause removal before and after
  detach, and pause a writer before and after publication, to distinguish interruption outcomes without sleeps.
- `winter:architecture` enforces the existing package graph. `winter:check` covers production and development builds,
  change notes and third-party notices on each CI host.
