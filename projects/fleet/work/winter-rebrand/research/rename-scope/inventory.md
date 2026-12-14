# Where the Blizzard name matters

In the application snapshot below, 24,759 of the 40,454 matching lines are Python imports. Moving `src/blizzard/` and
updating Python files that import the package directly touches **3,806 distinct files** before accounting for dynamic
imports, build paths and resource lookups. That makes the package move large by file count. It does not measure the work
of changing a running fleet.

## Tracked files containing each kind of reference

| Repository            | Revision       | Tracked | Blizzard | Role command | Environment name |
| --------------------- | -------------- | ------: | -------: | -----------: | ---------------: |
| `blizzard`            | `fe1275fb328b` |   8,255 |    4,491 |          638 |              423 |
| `blizzard-mock`       | `978682ed3bbf` |     514 |      335 |           23 |               80 |
| `blizzard-context`    | `9f0f014f63be` |     203 |      147 |           27 |               25 |
| `blizzard-infra`      | `f5697727e845` |     104 |       94 |           46 |               25 |
| `blizzard-usage`      | `437b4296b020` |      22 |       18 |           11 |                0 |
| Development workspace | `056152988b1f` |     638 |       44 |           12 |               19 |

Columns overlap. Each counts files, including tests, historical notes and generated content. Literal command searches
miss argument arrays, dynamically constructed commands and instructions already issued by a hub.

```sh
git grep -Iil blizzard "$revision" -- | wc -l
git grep -IEl '\bblizzard (hub|runner)\b' "$revision" -- | wc -l
git grep -IEl '\b(BZ|BLIZZARD)_[A-Z0-9_]+' "$revision" -- | wc -l
```

The package estimate is the union of the 2,021 tracked paths under `src/blizzard/` and Python files matching
`^[[:space:]]*(from|import) blizzard\b`. Of 3,285 files with such imports, 1,500 are already inside the tree.

## What a file count hides

- **Instructions outlive their sources.** The literal role commands occur in 61 files under `src/blizzard/hub/graphs/`
  and 33 under the infrastructure repository's `graphs/`. Editing these files says nothing about which graph versions
  queued work still uses.
- **A command can be absent from a prompt and still run.** The runner's `harness/worker_hooks.py` supplies heartbeat and
  session-end commands. `harness/harness_shared.py` supplies the default ask command on spawn and resume.
- **The Rust clients already consume old names.** In `projects/`, `hub-cli/src/sessions.rs` locates a saved session,
  `runner-cli/src/worker.rs` reads injected identity and `fleet-cli-core/src/wire.rs` sends scoped headers.
- **A deployment name can select data.** The infrastructure repository's `deploy/compose.yaml` uses the project name to
  derive volume names. A different project name can select a new volume even if the database filename is unchanged.
