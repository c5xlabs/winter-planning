---
name: lint-scenarios
external: github:paul-gross/winter#726
depends-on:
  - lint-command
---

# Recorded scenarios of `winter lint`

Records `winter lint` against the reference tool and replays it against the binary, proving the `--json` events, every
exit, and the unchanged tree of [lint.md](../spec/lint.md), [scopes.md](../spec/scopes.md),
[builtin-checks.md](../spec/builtin-checks.md), and [exemptions.md](../spec/exemptions.md) end to end under
`decision:functional-parity`. Delivers the reference-parity half of every product requirement of the epic. Replay
compares the exit code, the JSON events, and the tree, files, and git state; the human report is text and is proven by
the tests of `lint-command`. Each registered deviation carries its decision and expected result:
`decision:reference-crashes` for a manifest that is not UTF-8 and for a finding whose `file` holds NUL,
`decision:agent-ready-operation/context-quality/builtin-checks` for `required_services` in an extension manifest, and
`decision:agent-ready-operation/extension-declarations/manifest-policy` for a manifest the reference reads and the
binary refuses.

## Change

- Scenarios under `scenarios/lint/`, recorded with `cargo dev record`, over fixture workspaces with project checkouts,
  environment worktrees, and standalones that clone fixture remotes holding a `winter-ext.toml`; lint scripts are
  `/bin/sh` files of the fixture using base utilities alone.
- Each `--json` step compares its stdout as JSON lines (`stdout = "json-lines"`). A message inside the events that the
  binary words differently under `decision:functional-parity`, is named by a `message_text` pointer: a TOML parse
  error's cause, both `/message` and `/remediation` of the no-provider warning, and `/message` of the `[z-a]` warning,
  whose cause is exemptions.md's `GlobError` text.
- Each deviation scenario carries `[deviation] decision = "<id>"` and its `expected/`, with the reference's `record/`
  unchanged.
- No production code changes.

## Acceptance

- Scope scenarios (`workspace:scenario`), each with a `--json` step: no name from inside environment `alpha`, from the
  root, and with `WINTER_INVOCATION_CWD=alpha` from the root; `--all`; a project name; an environment name; three names
  out of order; a glob matching a project and an environment; and the refusals, each exit 1 with an empty JSON stream: a
  name with `/`, a name with `--all`, an unknown name, a standalone's name, `workspace`, a name both a project and an
  environment, and `--changed` outside a repository.
- A glob matching nothing as a text step, pinning exit 0 and an unchanged tree.
- `--changed` scenarios from inside a checkout: staged, unstaged, untracked, an untracked directory, and a rename, with
  an unpushed commit on a tracked branch; no upstream with `origin/<main_branch>`; neither; no changed file, whose
  events are `started` and a `finished` of zeros.
- Check scenarios: `extractability` with an undeclared, an unknown, a declared uninstalled, and a core-to-extension
  reference, a fenced and a marked reference, an import across modules, and a `requires` cycle; `file-size` with an
  eagerly imported file, a reference-threshold file, `[core_checks.file_size]` overrides, and a gitignored file;
  `required-services` with a malformed and a valid-shaped entry and no provider active.
- Contributor scenarios: a workspace lint script with findings and a non-zero exit; a missing script; an extension's
  script under its prefix; `adopt_extensions = "none"`; an extension manifest that does not parse.
- Exemption scenarios, with and without `--show-ignored`: repository `paths` and `checks`; workspace `paths`, `repos`,
  and `repo."<name>"`; a `config.local.toml` `[lint.ignore]` replacing the shared one; a rule matching no file, one that
  suppressed nothing, and one whose content was outside the run; an unknown key, a wrong type, an empty pattern, an
  unknown repository name, `[z-a]`, and a checked repository's `winter-ext.toml` that does not parse as TOML, its cause
  under a `message_text` pointer.
- Exit scenarios: a failing finding exits 1; warnings and suppressed findings alone exit 0.
- Deviation scenarios, each with its decision and `expected/`: a checked repository whose `winter-ext.toml` is not
  UTF-8, and a lint script printing a finding whose `file` holds NUL with a rule present, under
  `decision:reference-crashes`; an extension manifest declaring `required_services`, under
  `decision:agent-ready-operation/context-quality/builtin-checks`; an extension manifest declaring `[provides]` with a
  lint script, under `decision:agent-ready-operation/extension-declarations/manifest-policy`.
- `cargo dev gate full` exits 0 (`workspace:full-gate`).

## Out of scope

- A candidate environment directory that cannot be listed, the deviation of scopes.md, Resolution: the scenario format
  cannot make a directory unreadable, so the component test of `lint-scopes` proves it.
- `required-services` with an active provider: the reference activates a provider through `[capabilities] service` and
  an extension, the binary through a built-in provider's configuration file (`decision:builtin-service-providers`), so
  the component tests of `required-services` prove it.
