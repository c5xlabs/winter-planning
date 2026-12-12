# Maintain runners on a registered host

For `epic:rust-runner-cli/membership`.

## Manage one registered identity (product:membership-parity)

The host applies the requested change to the named runner while serving other runners.

Acceptance:

- Add pairs each project with its workspace and reports an invalid binding before registration. Retirement refuses a
  runner holding chunks unless `--force` releases them. Other runners on the host continue to work.
- Token replacement strips trailing line endings, refuses empty stdin and never echoes the token. An ambiguous target or
  retired identity cannot redirect a write.
- A missing host fails without editing any host file, environment file or stopped store.
