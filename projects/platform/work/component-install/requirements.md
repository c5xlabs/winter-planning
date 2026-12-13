# Winter component install requirements

For `epic:component-install`.

## Fetch a named release (product:install-component-version)

A person can fetch a specific published release of the Workspace, hub, or runner component for their machine.

Acceptance:

- `winter install workspace|hub|runner <version>` places that release for the current machine's platform in the shared
  version cache, after which `winter <role>` can run it when it is selected.
- Fetching a release already in the cache succeeds without downloading it again.
- A cached entry that `winter <role>` would refuse is reported as a failure naming that entry, and is not replaced.
- Fetching does not change any selection: no workspace pin, `.winterrc`, or user-selected default.
- Releases of different components and versions fetched side by side do not overwrite one another.
- `winter --help` lists `install` among the platform's own commands.

## Rehearse a component release from a fork (product:workspace-rehearsal)

A maintainer can try a public fork's release with the production launcher under
`decision:component-install/workspace-rehearsal`.

Acceptance:

- `winter install <role> <version>` uses `WINTER_<ROLE>_RELEASE_REPO=owner/repo` for that exact version, including a
  candidate. The outcome identifies the repository and the cache home to use for the trial.
- Workspace, hub and runner each have their own override. Setting one leaves the others on their usual repositories.
  With several set, each install uses only the variable for its role.
- A missing release, missing target or bad checksum fails the rehearsal without trying the official repository.
- An official build and two forks of the same version can coexist. Running the selected version with the reported cache
  home uses the fork's build. An ordinary launch still sees only the ordinary cache.
- An invalid override fails only the matching explicit install without fetching or changing any files. Installation from
  selections and normal launches ignore all repository overrides.

## Fetch what the current selections need (product:install-selected-versions)

A person can fetch every release their current selections need without first working out which versions those are.

Acceptance:

- `winter install` with no component fetches each role's effective selection using the dispatch precedence, including
  inherited `.winterrc` selections and user-selected defaults, skipping cached releases and roles with no selection.
- The result lists each selected version and whether it was fetched, already present, or failed.
- One failed fetch does not stop the others, and the command reports failure if any fetch failed.
- A selection file that cannot be read is reported as that role's failure, and the other roles continue.
- When no role has a selection, the command fetches nothing, names the files it searched, and reports failure.

## Trust what was fetched (product:verified-install)

A person can rely on a fetched release being the one that was published, and on the cache never offering a partial
download to run.

Acceptance:

- A release whose download does not match its published verification data is rejected and never becomes runnable.
- A failed fetch or an interruption before publication leaves no new entry. Once published, the complete entry stays
  available even if the installer is interrupted. If it cannot confirm the entry will survive a system crash, it reports
  the release as fetched with a warning.
- Two fetches of the same release running at once leave one usable entry.
- The next fetch of that release clears any temporary files left by an interruption.

## Explain fetch failures (product:explain-install-failure)

A person or agent is told why a release could not be fetched and what to change.

Acceptance:

- The error distinguishes an unknown version, a release not published for this machine's platform, a network failure, a
  failed verification, a release that needs a newer `winter`, and a release whose contents are not a usable component.
- A `winter <role>` invocation that stops because its selected version is not cached names a command that fetches it
  into the cache that launch searched, even with a rehearsal override exported.
- Fetching needs network access only to download; running a cached release needs none.
