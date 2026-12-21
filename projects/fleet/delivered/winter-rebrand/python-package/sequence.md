# Rename the Python package and its build: sequence

An old package on a developer's machine can hide a broken build, and a wheel can ship without its board or prompts. Let
the mock fleet accept either package name first, then rename everything in one build and compare the wheel with the one
before it. The three slices total **10 relative points** on a 1, 2, 3, 5, 8, 13, 20 scale.

## Slices

**1. mock-layout** (2)

The mock fleet's parity tests import the application by its current package name. Teach them to read the package root
from the application's project metadata, so the move needs no simultaneous change in the mock repository.

**2. namespace-move** (5)

Move the distribution and imports. Verify the renamed wheel through the current release workflow and both in-place
upgrade paths.

- Depends on: mock-layout, so mock parity passes on the renamed application.

**3. service-command** (3)

Add `winter-fleet`, put a notice on the old command names, and switch the image, service units, deployment scripts and
documentation to the new name. It ships in the same release as the move.

- Depends on: namespace-move, for the package the command belongs to.

## Story map

```mermaid
flowchart TD
  S1["1. Mock layout (2)"]
  S2["2. Namespace move (5)"]
  S3["3. Service command (3)"]
  S1 --> S2
  S2 --> S3
```
