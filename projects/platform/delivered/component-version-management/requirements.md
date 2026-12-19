# Component version management requirements

For `epic:component-version-management`.

## Install without a version number (product:versionless-install)

A person can install just Workspace, hub, or runner without looking up a release number under
`decision:component-version-management/install-scope`.

Acceptance:

- `winter install <role>` installs that role's effective selection. Only when there is no selection does it choose the
  latest stable release for that role and machine. An unreadable or invalid selection is an error, not a missing one.
- `winter install <role> latest` requests the latest stable release even when another version is selected. Winter
  reports the exact version installed and, if different, which version will still run.
- Latest means the highest stable version published for the role and machine. A newer prerelease is skipped. If there is
  no stable release, Winter says so and installs nothing.
- Neither form changes selections. `winter install` still installs only selected roles, and an explicit version still
  requests exactly that release.
- Only `winter install <role> <version>` can use the matching repository override from `epic:component-install`.
  Versionless installs, discovery, normal launches and management commands ignore these overrides, even malformed ones.
  This includes `use` and `run` with an exact version.

## Run a component on first use (product:first-run-install)

A person can run a component on a new machine without a separate installation command. With no selection, Winter sets
the user's default under `decision:component-version-management/first-run-selection`.

Acceptance:

- With a selected version, `winter workspace`, `winter hub`, and `winter runner` run that exact release. If missing,
  Winter fetches and verifies it before running the original command with its arguments. A project selection never
  creates or changes a user default.
- With no selection, the first invocation chooses the same stable release as `winter install <role>`. Once the verified
  release is available, Winter saves its exact version as the default for that role and tells the person what it saved.
- If saving fails, Winter explains why, keeps the verified download and stops before launch. A later launch error or
  unsuccessful component command leaves the saved default in place.
- Simultaneous first runs use the first saved selection under
  `decision:component-version-management/competing-defaults`.
- Subsequent invocations using that default run the cached release without checking for updates, even after a newer
  stable release appears.
- An unreadable or invalid selection is an error, not an absent selection. A failed download, failed verification, or
  unusable cache entry stops the command with a reason and a next step. None of these failures sets a default or causes
  Winter to substitute another release.

## Choose a default (product:component-default)

A person can set, change, or clear a user-wide default for each role under
`decision:component-version-management/use-scope`. The same commands manage a default saved on first use under
`decision:component-version-management/first-run-selection`.

Acceptance:

- `winter use <role> <version>` sets that role's exact user default, installing and verifying the release first if
  needed. If installation fails, the previous default stays in effect.
- `winter use <role> latest` resolves the latest stable release as in `product:versionless-install` and saves its exact
  version. Neither form changes another role's default.
- A Workspace pin or applicable `.winterrc` selection still wins under `decision:launcher-shim/version-scope`. Winter
  reports when a local selection overrides the default and identifies its source.
- `winter use <role> --clear` clears only that default, leaving installed releases and project selections intact.
  Without another selection, the next online invocation follows the first-run rules again.
- `winter use` rejects `--local` and never writes a workspace pin or `.winterrc`.
- If the role's default changes while `winter use` is in progress, Winter keeps the newer choice and asks the caller to
  retry under `decision:component-version-management/competing-defaults`.

## Update component defaults (product:component-update)

A person can check for newer stable releases and choose when to upgrade their defaults. Updates apply to user defaults
under `decision:component-version-management/update-scope`.

Acceptance:

- `winter update` checks every configured user default, including those saved on first use. `winter update workspace`,
  `winter update hub`, and `winter update runner` each target only the named role. If there is no default to update,
  Winter says so and creates none.
- `winter update --check` reports each current default and the latest stable release for that role and machine, even
  when the default is already as new or newer. `winter update <role> --check` limits that comparison to one role. Both
  use the rule in `product:versionless-install` without downloading a component or changing a selection.
- When a newer stable release exists, Winter installs and verifies it before switching the default. It reports the
  change, for example `workspace 1.2.3 → 1.3.0`, and keeps the previous installation available for rollback.
- When no newer stable release exists, Winter reports that outcome and leaves the default alone. It never downgrades a
  default or upgrades it to a prerelease.
- A workspace pin or inherited `.winterrc` still wins. If it overrides the updated default, Winter identifies the
  selection and version that will still run here.
- If another command changes the default during an update, that role's update fails and asks the caller to retry without
  overwriting the newer choice under `decision:component-version-management/competing-defaults`.
- A failed update leaves that role's default untouched. Winter explains the failure, continues with the other requested
  roles, and reports overall failure if any role failed.

## See installed and available versions (product:component-inventory)

A person can see what they have locally and what they could install for their machine.

Acceptance:

- `winter list` lists installed versions by role for this machine. `winter list <role>` shows only that role. Both work
  offline and distinguish the user default from the version selected here, even when they differ.
- The local listing identifies the selection source, marks a selected but uncached version as not installed, and says
  when no version is selected. A default saved on first use appears like any other user default.
- `winter list <role> --available` lists published releases for that role and machine, distinguishes stable releases
  from prereleases, and marks which versions are installed.
- Listing versions neither installs a release nor changes a selection.

## Explain the current selection (product:current-component)

A person can tell which version each role would run from the current directory and why.

Acceptance:

- `winter current` shows one result per role with the selected version and its source under
  `decision:launcher-shim/version-scope`. For a workspace pin or inherited `.winterrc`, it names the file that won.
- A selected but uncached version is shown as missing. With no selection, Winter explains that first use would resolve
  the latest stable release. An invalid selection is reported as an error, not as an invitation to use the latest.
- The command works offline without installing a release, running a component, or setting a default.

## Locate the selected executable (product:component-path)

A script can ask Winter for the executable it would run here.

Acceptance:

- `winter which <role>` prints only the absolute path of the selected, usable executable to standard output.
- If there is no selection or the selection is invalid, missing, or unusable, the command fails with a reason on
  standard error and no path on standard output.
- Looking up a path works offline and never installs or runs a component or changes a selection.

## Run a version once (product:one-off-version)

A person or job can try an exact release for one invocation without changing what the next command runs.

Acceptance:

- `winter run <role> <version> -- <args>` runs the named version even when a different one is pinned or selected by
  default. For example, `winter run workspace 1.2.0 -- ws status` passes `ws status` to Workspace 1.2.0.
- Winter reuses a valid cached release or fetches and verifies that exact version before running it. If it cannot obtain
  the requested release, it fails without running a different version.
- The caller receives the component's output and exit status. Success or failure leaves pins, `.winterrc` files, and
  user defaults untouched, even when the role had no previous selection.
- Offline, the command can run a cached release. A missing version produces the install hint from
  `product:offline-components` without contacting the release source.

## Remove an installed release (product:remove-component-version)

A person can reclaim space by removing an installed release, subject to
`decision:component-version-management/uninstall-protection`.

Acceptance:

- `winter uninstall <role> <version>` removes only that exact release for this machine. Other versions, other roles, and
  all selection files stay intact.
- Winter blocks removal of the current selection and the user's default, even if they differ. It identifies what
  protects the release and explains how to change or clear the selection. There is no force override.
- If an unprotected release is already absent, Winter reports `already-absent` and exits successfully.
- If another workspace later requests a removed release, Winter treats it as missing and honours that workspace's pin.

## Work offline (product:offline-components)

A person or unattended job can prevent the launcher from contacting a release source, even on first use, under
`decision:component-version-management/offline-controls`.

Acceptance:

- `winter --offline <command>` enables offline mode for one invocation. `WINTER_OFFLINE=1` enables it for every
  invocation that inherits the setting. Either control alone is sufficient.
- Without `--offline`, an unset or empty `WINTER_OFFLINE` or a value of `0` permits online access. Any value other than
  empty, `0` or `1` stops the command before a release request and explains the accepted values.
- Offline, a cached selection runs without a release lookup. An install request for an already cached exact version
  succeeds without downloading it again.
- An explicit fork install checks only that repository's rehearsal cache, including offline. A missing release in one
  cache cannot be satisfied by a copy in another. The install hint explains how to populate the intended cache.
- If an offline command needs a missing release, Winter names it and shows the exact install command to run when online.
  `winter current` and `winter list` can still report missing versions without needing to install them.
- With no selection, `winter <role>` explains how to select an installed version with `winter use`. It never guesses
  which cached version to run or creates a default automatically while offline.
- Requests that require published release information, including `latest`, the available listing, `winter update`, and
  `winter update --check`, explain why they cannot complete offline and leave defaults unchanged.
