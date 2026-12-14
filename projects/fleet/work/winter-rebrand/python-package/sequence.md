# Rename the Python package and its build: sequence

An old package on a developer's machine can hide a broken build. Capture what the existing wheel provides, then compare
the renamed package with it on a clean machine. The three slices total **10 relative points** on a 1, 2, 3, 5, 8, 13, 20
scale.

## Slices

**1. package-baseline** (3)

Build the current wheel and image in isolation. A comparison that already catches missing resources can explain what
changed when thousands of paths move.

- Depends on: `epic:winter-rebrand/client-adoption` for the workflow to compare across builds and the writer hold it
  probes.
- Check first: the separately authorized release removing the Python `blizzard hub` and `blizzard runner` clients, which
  no epic owns, has shipped, so the baseline and the move start without them.

**2. mock-layout** (2)

The mock fleet's parity tests import the application by its current package name. Teach them to read the package root
from the application's project metadata, so the move needs no simultaneous change in the mock repository.

**3. namespace-move** (5)

Move the distribution and imports, and verify the renamed wheel through the current release workflow and both in-place
upgrade paths before changing service commands or the repository address.

- Depends on: package-baseline, for the comparison and the installed baseline to upgrade; mock-layout, so mock parity
  passes on the renamed application.

## Story map

```mermaid
flowchart TD
  S1["1. Package baseline (3)"]
  S2["2. Mock layout (2)"]
  S3["3. Namespace move (5)"]
  %% hidden link stacks the independent first two slices
  S1 ~~~ S2
  S1 --> S3
  S2 --> S3
```

Package-baseline and mock-layout can be built at the same time; both must land before the package moves.
