# Python package identity

For `epic:winter-rebrand/python-package`.

## Build under the Winter name (product:build-identity)

A maintainer can find, build and install the Fleet distribution under its own name without replacing the Winter launcher
or either Rust client. The exact pair of names is `decision:winter-rebrand/python-names`.

Acceptance:

- A fresh checkout, editable development install and built wheel agree on the distribution and import names. A
  maintainer can run the documented build, export and compatibility tools without an old package installed.
- The wheel contains both service implementations and their web apps. A maintainer can build the hub image from that
  wheel and identify the same release version on each.

## Keep a package-only upgrade mechanical (product:package-continuity)

An operator can replace the Python distribution without also migrating the installation's configuration or data.

Acceptance:

- On a copy of an existing installation, each service starts with its original settings and serves the same work.
  Built-in graphs, prompts and browser assets remain available outside the source tree.
- `blizzard`, `blizzard-hub` and `blizzard-runner` still reach the intended service under
  `decision:winter-rebrand/compatibility`. The same Rust clients can complete a workflow before and after the package
  change without editing the command or parsing its result differently.

## Run the services by the new name (product:service-command)

An operator runs and maintains the services with `winter-fleet`, and can tell which of their commands to change before
the old names go. The names follow `decision:winter-rebrand/service-names`.

Acceptance:

- Every command that hosts, sets up, repairs or inspects a machine's own hub or runner has the same arguments, output
  and exit status under `winter-fleet` as under `blizzard`.
- `winter-fleet` offers no command that only talks to a running hub or runner. Trying one names its `winter hub` or
  `winter runner` replacement.
- Each old name prints one notice naming its replacement, and never on the data stream a script reads.
- The image, service units, deployment scripts and documentation use `winter-fleet`, so a new installation sees no
  notice.
