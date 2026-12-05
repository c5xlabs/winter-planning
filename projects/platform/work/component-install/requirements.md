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
- An interrupted or failed fetch leaves no cache entry that `winter <role>` would try to run.
- Two fetches of the same release running at once leave one usable entry.
- What an interrupted fetch left behind is cleared by the next fetch of that release.

## Explain fetch failures (product:explain-install-failure)

A person or agent is told why a release could not be fetched and what to change.

Acceptance:

- The error distinguishes an unknown version, a release not published for this machine's platform, a network failure, a
  failed verification, a release that needs a newer `winter`, and a release whose contents are not a usable component.
- A `winter <role>` invocation that stops because its selected version is not cached names the `winter install` command
  that would fetch it.
- Fetching needs network access only to download; running a cached release needs none.
