# Fleet CLI release requirements

For `epic:fleet-cli-release`.

## Find both clients on the Fleet release (product:published-clients)

An operator choosing a Fleet release can find the matching Hub and Runner clients on the same release page under
`decision:fleet-cli-release/release-unit`.

Acceptance:

- From the first cut with client support, every new line offers both clients for Linux and macOS on x86_64 and ARM64,
  including candidates and patches. Older verifiable releases still pass with their original downloads.
- Operators can try the candidate for each stable release, including an urgent patch, before promotion under
  `decision:fleet-cli-release/patch-candidates`.
- Both clients report the Fleet version, including the full `-rc.N` suffix on a candidate.
- The release notes cover client changes and any upgrade steps alongside the service changes. The stable release keeps
  the candidate's notes, including newly enabled features.

## Install either client on its own (product:install-either-client)

An operator can use `winter` to install the client a machine needs without changing the running services or the other
client.

Acceptance:

- Before the repository moves, a maintainer can try each published client from `paul-gross/blizzard` using
  `product:platform/component-install/workspace-rehearsal` without changing the operator's ordinary installation.
- `winter install hub <version>` and `winter install runner <version>` each fetch only the requested role. Neither
  command changes the selected versions.
- With only the chosen client installed and selected, `winter hub` or `winter runner` can show help and report its
  version without Python, a compiler, a checkout or a running service.
