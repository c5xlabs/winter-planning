# Rename the Python package and its build: sequence

An old package on a developer's machine can hide a broken build. Capture what the existing wheel provides, then compare
the renamed package with it on a clean machine. The two slices total **8 relative points** on a 1, 2, 3, 5, 8, 13, 20
scale.

## Slices

**1. package-baseline** (3)

Build the current wheel and image in isolation. A comparison that already catches missing resources can explain what
changed when thousands of paths move.

- Depends on: `epic:winter-rebrand/client-adoption` for the workflow to compare across builds.
- Check first: the location of the active Python project.

**2. namespace-move** (5)

Land the mock reader after testing both layouts. Then move the distribution and imports, and verify the renamed wheel
through the current release workflow before changing service commands or the repository address.

- Depends on: package-baseline for the comparison and installed workflow.
- Decide first: the name pair in `decision:winter-rebrand/python-names`.

## Story map

```mermaid
flowchart TD
  S1["1. Package baseline (3)"]
  S2["2. Namespace move (5)"]
  S1 --> S2
```

The comparison must work before the package moves.
