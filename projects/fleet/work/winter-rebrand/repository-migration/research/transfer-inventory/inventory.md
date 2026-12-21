# What the move must carry

Read on 2026-12-21, before any transfer. The snapshot and the clone scan come from the `blizzard` repository's
`scripts/transfer_inventory.py`. Retake the snapshot immediately before the transfer; the counts below only show its
scale.

## Repositories

| Current                         | Destination                      | GitHub id  | Visibility | Tags | Releases | Issues and pull requests |
| ------------------------------- | -------------------------------- | ---------- | ---------- | ---: | -------: | -----------------------: |
| `paul-gross/blizzard`           | `c5xlabs/winter-fleet`           | 1299244788 | public     |   17 |       11 |                    2,956 |
| `paul-gross/blizzard-infra`     | `c5xlabs/winter-fleet-infra`     | 1317168087 | private    |    0 |        0 |                       26 |
| `paul-gross/blizzard-mock`      | `c5xlabs/winter-fleet-mock`      | 1299244861 | public     |   16 |        0 |                      244 |
| `paul-gross/blizzard-context`   | `c5xlabs/winter-fleet-context`   | 1314412748 | public     |    0 |        0 |                      953 |
| `paul-gross/blizzard-usage`     | `c5xlabs/winter-fleet-usage`     | 1454264526 | public     |    0 |        0 |                        0 |
| `paul-gross/blizzard-workspace` | `c5xlabs/winter-fleet-workspace` | 1299244899 | public     |    1 |        0 |                       14 |

One account owns every source repository and administers `c5xlabs`, which is on GitHub's free plan. No destination name
is taken. No pull request is open, and the nine open issues are all in `paul-gross/blizzard`. All 121 release assets
carry a digest, so the comparison covers their bytes.

`paul-gross/blizzard-product` and `paul-gross/blizzard-discovery` are archived and stay. The `winter-*` extensions under
`paul-gross` stay too; this epic does not move them.

## Owner actions

Nobody can make these with a commit.

| Item                   | What was found                                                                                                                                                                                          | Action                                                                                                                                   |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Hub image package      | `ghcr.io/paul-gross/blizzard-hub` belongs to the user account, not to the repository                                                                                                                    | Keep it public, for rollback. After the first publish, make `ghcr.io/c5xlabs/winter-fleet-hub` public, which the organization must allow |
| Branch protection      | `blizzard`, `blizzard-mock` and `blizzard-context` protect `master` and bind admins                                                                                                                     | Read each back with `blizzard:manual-branch-protection` and reapply what is missing                                                      |
| Release rulesets       | `blizzard` and `blizzard-mock` each have three: release branches change by pull request, release tags are cut by maintainers, and they are permanent                                                    | Read back, with the bypass role release cuts rely on                                                                                     |
| Actions                | Enabled everywhere with a read-only default token. Only `blizzard-infra` holds repository secrets                                                                                                       | Confirm the organization's policy allows the same actions, and that `winter-fleet-infra`'s gate still reads its private module           |
| The hub's forge access | The moving repositories' records use the GitHub App installed for `paul-gross`. A second app is installed for `c5xlabs` and serves the `winter` project's repositories                                  | Give the `c5xlabs` app access to the moved repositories, and switch the records to its credential                                        |
| Hub records            | Four work sources (`blizzard`, `blizzard-context`, `blizzard-infra`, `blizzard-mock`) and five repositories (those and `blizzard-usage`) name a moving address. One chunk is unfinished, in `not_ready` | Repoint the nine records after the transfer. Finish or close the chunk before it                                                         |

## Runner hosts

Both hosts hold two workspace records, `blizzard` and `winter`, both active. Each names a `root` directory and
environments, and none holds a repository URL. The transfer therefore changes no stored workspace record: a host follows
its workspace's `.winter/config.toml` and the remotes of the clones under that root.

On one host the file declares both workspaces with the same roots and base branches as its store. The other host's file
declares neither, so its store is the only record.

## Clones

Repointing a clone covers its worktrees, which share its remotes. On each runner host the clones to repoint are:

- the workspace repository, and its `blizzard`, `blizzard-context`, `blizzard-mock` and `blizzard-usage` sources;
- its installed `context` and `usage` extensions, separate clones of `blizzard-context` and `blizzard-usage`;
- the `usage` extension of the `winter` development workspace.

A machine used for deployment also has `blizzard-infra`. On one machine the workspace repository's remote goes through a
custom SSH host alias, which selects a key: change its path and keep the alias. Two lab workspaces outside the fleet
also hold clones of the workspace repository.

## Versioned references

Files on `master` naming a moving repository's address, apart from history, fixtures and prose links:

| Repository         | Where                                                                                                                                                       | Changes in                                   |
| ------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| `blizzard`         | Image: `release.yml`, `push.yml`, `scripts/release-inventory.sh`, `packaging/docker/`, and the install, verifying and CI guides                             | `official-install`                           |
| `blizzard`         | Publisher: `fleet-cli-release.toml`, `scripts/verify-release.sh`, `scripts/fleet_launcher.py`, `scripts/fleet_install.py`, `scripts/export-requirements.sh` | `release-rehearsal`, then `official-install` |
| `blizzard`         | Sibling checkouts: the `resolve-mock-ref` action and `gate.yml`                                                                                             | `transfer-bindings`                          |
| `blizzard`         | Links the product shows: change-note rendering, CLI and API help, the exported OpenAPI documents and generated clients, systemd units                       | `transfer-bindings`                          |
| `blizzard-mock`    | The `resolve-blizzard-ref` action                                                                                                                           | `transfer-bindings`                          |
| `blizzard-context` | `gate.yml`, and the commands in its verification pages                                                                                                      | `transfer-bindings`                          |
| `blizzard-usage`   | The install snippet in `README.md`                                                                                                                          | `transfer-bindings`                          |
| `blizzard-infra`   | `deploy/release.env`                                                                                                                                        | `official-install` prepares it, unmerged     |
| Workspace          | Six URLs in `.winter/config.toml`, and the release, deployment and contributing procedures                                                                  | `transfer-bindings`                          |
| `c5xlabs`          | The `usage` extension URL in `winter-dev`'s `.winter/config.toml`, and links in the READMEs of `winter`, `winter-dev` and `winter-workspace`                | `transfer-bindings`                          |
