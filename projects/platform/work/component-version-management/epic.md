---
epic: component-version-management
refinement: final
status: in-progress
external: github:c5xlabs/winter#81
---

# Manage Winter component versions

This standalone epic supports `epic:workspace/rust-adoption/workspace-release` and the same first-run experience for hub
and runner. Its product requirements live in [requirements.md](./requirements.md).

## The problem

Someone who has just installed `winter` wants to type `winter workspace` and start work. Even with `winter install`,
they have to find a release number and edit a selection file first. Joining a project that already pins a version still
takes a separate download step. After working on several projects, they have to inspect files by hand to tell which
versions they have, which one will run, and what they can remove. Reproducing a bug on another release means changing a
selection and remembering to put it back.

## The outcome

`winter workspace` runs the selected release, fetching and verifying it first if it is missing. With no selection, the
first online invocation chooses the latest stable release for the machine and saves that exact version as the user's
Workspace default under `decision:component-version-management/first-run-selection`. The same applies independently to
`winter hub` and `winter runner`.

A person can list installed releases, see which one will run here and why, and get its executable path for a script.
They can try another version for one command without changing what runs next. When ready to upgrade, they can check for
updates and change one or all of their defaults without overriding a project. They can switch back to a previous release
or remove it when they no longer need it. Someone preparing for offline work can install ahead of time and tell Winter
never to download a component during a run.

## What this epic is not

- Editing project pins or inherited `.winterrc` files by command.
- Automatically upgrading an existing selection when a newer release appears.
- Updating the `winter` launcher itself or deciding how Homebrew installs components (`decision:homebrew-components`).

## Depends on

- `epic:launcher-shim`, for per-role version selection and running cached releases.
- `epic:component-install`, for verified installation of the exact release this epic selects under
  `decision:component-version-management/install-scope`.
