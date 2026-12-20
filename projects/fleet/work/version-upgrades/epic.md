---
epic: version-upgrades
refinement: outline
status: planned
---

# Version upgrades

A standalone epic; its requirements are inline below.

## The problem

The fleet is built on languages, a database, and libraries that other people release and eventually stop supporting.
Node 22, which builds and tests the board, gets no security fixes after April 2027. Nothing is broken today, so nobody
is prompted to move, and whoever finally has to does it under a deadline, with several years of changes arriving at
once. An operator who runs the hub on the Postgres version we ship inherits the same problem with their own data in it.

## The outcome

The fleet is built, tested, and shipped on versions with years of support ahead of them. An operator takes the release
that brings them as they take any other, and where their own data has to move, they are told beforehand and given the
steps.

## The migrations

Versions are as of December 2026. Each migration aims for the newest version that everything around it accepts when the
work starts.

### Major

| What                                  | From    | To       | Worth knowing                                                                          |
| ------------------------------------- | ------- | -------- | -------------------------------------------------------------------------------------- |
| Node                                  | 22      | 26       | First, for the April 2027 date; 26 is supported until April 2029                       |
| Python                                | 3.12    | 3.14     | What we build and run on; installing on 3.12 still works                               |
| Postgres                              | 16      | 18       | The version the compose file ships and the tests run against; stored data must move    |
| Vitest, with its browser package      | 4       | 5        | Runs the board's tests                                                                 |
| jsdom                                 | 28      | 31       | Board tests                                                                            |
| Analog's Angular plugin               | 2       | 3        | Board tests                                                                            |
| TypeScript, in the Playwright tests   | 5.9     | 6.0      | Matches the board                                                                      |
| DuckDB, for Python and Node           | 1       | 2        | Tests only                                                                             |
| PyArrow                               | 25      | 26       | Writes the optional Parquet export                                                     |
| `cryptography`                        | 50      | 51       | Seals stored secrets, so existing ones must still open                                 |
| `toml` in the Rust CLI                | 0.9     | 1        |                                                                                        |
| `serde_yaml` in the Rust CLI          | 0.9     | Replaced | Marked deprecated, with no newer version                                               |
| CI actions, in every fleet repository | Various | Latest   | Includes `checkout` 5 to 7 and `setup-uv` 7 to 10; `blizzard-infra` is furthest behind |

### Minor

Smaller steps are taken in the same pass, so each part of the fleet is moved and proven once:

- **Board:** Angular 22.2 to 22.3, Storybook 11.0.3 to 11.0.7, Vite 8.3 to 8.4, and the ESLint packages.
- **Hub and runner:** SQLAlchemy 2.0 to 2.1, FastAPI 0.142 to 0.168, Uvicorn 0.51 to 0.58, Pydantic 2.13 to 2.14,
  Alembic 1.18 to 1.20, and OpenTelemetry 1.45 to 1.46. SQLAlchemy and FastAPI deserve the closest look: the first
  carries every read and write, and the second's releases below 1.0 can change behavior.
- **Rust CLI:** `sha2` 0.10 to 0.11, `rand` 0.9 to 0.10, and `base64` 0.22 to 0.23.
- **Tooling:** Playwright 1.62 to 1.66, Ruff 0.15 to 0.17, ast-grep 0.45 to 0.51, and uv 0.13 to 0.14.
- **`blizzard-mock`** takes the same versions as `blizzard` wherever they share a dependency.

## What this epic is not

- A move to TypeScript 7. Angular and the lint tools still require a version below 6.1.
- A move to Python 3.15 or Postgres 19, which are each only weeks old.
- A standing promise to stay on the latest version. A later round of upgrades worth planning is its own epic.

## Requirements

### Supported foundations (product:supported-foundations)

Whoever builds or runs the fleet does so on versions of Node, Python, and Postgres that still get fixes.

Acceptance:

- The fleet's builds, tests, and shipped hub image use the new versions before support for Node 22 ends.
- Each repository names one version of each, the same in CI as on a developer's machine.
- Blizzard still installs and runs on Python 3.12.

### Operators keep their data (product:upgrade-keeps-data)

An operator who takes the release finds everything where they left it.

Acceptance:

- An operator on the shipped Postgres has written steps for moving their data to the new version, proven on a hub with
  real history.
- The upgrade notes say before the upgrade that those steps are needed, and starting the new version on old data never
  damages it.
- An operator who runs their own Postgres 16, or uses SQLite, has nothing to do.
- Secrets stored before the upgrade still open after it.

### Libraries brought up to date (product:libraries-current)

Someone working on the fleet meets the current documentation and fixes for the libraries it uses.

Acceptance:

- Every migration listed above is done, or is recorded with the reason it was left.
- No dependency the fleet declares directly is one its maintainers have marked deprecated.
- An operator sees no change in how the board, the CLI, or the daemons behave.
- Each foundation, and each library that touches stored data or secrets, lands as its own change, so one can be undone
  without the rest.
