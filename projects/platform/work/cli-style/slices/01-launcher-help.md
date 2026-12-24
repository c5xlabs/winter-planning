---
name: launcher-help
external: github:c5xlabs/winter#136
code:
  - winter/crates/platform/src/cli.rs::command
  - winter/crates/platform/src/cli.rs::SURFACE
  - winter/crates/platform/src/cli.rs::select_route
---

# Lead the launcher's help with the tools

Repository: `c5xlabs/winter`. `winter --help` prints clap's list of version commands first, then a text block with
`Component commands`, a paragraph on offline use, and the Python commands. Replace it with the screen in
[Screens](../spec.md#screens), and move what leaves it into two guides ([Launcher guides](../spec.md#launcher-guides)).
Delivers the launcher's part of `product:find-the-command` and `product:guides-out-of-the-way`, under
`decision:cli-style/legacy-guide`.

## Change

- `winter`, `winter -h`, `winter --help`, and `winter help` print exactly the proposed screen. The three tools stay
  outside clap's command list, because a registered name would be parsed by clap instead of passed on unread.
- `winter help <command>` prints that command's help. For a tool it hands over the rest with `--help` appended.
- `winter context` prints an overview, and `winter context offline` and `winter context legacy` print the two guides.
- The summary of each version command in its own help becomes the one on the screen. `uninstall` describes its two
  arguments.
- No route, option, exit code, or refusal changes. Python commands are still forwarded, and the refusal that names
  `enable-legacy-winter` keeps its text, which comes from `legacy.rs` and not from help.

## Acceptance

- The four spellings print the proposed screen byte for byte, and it names no Python command, `enable-legacy-winter`, or
  `winter init` (`winter:unit-test`). This replaces the assertions of
  `help_advertises_the_dispatch_surface_within_width`.
- `winter context legacy` lists exactly the names in `LEGACY_COMMANDS`, so the list still can't drift from what is
  forwarded (`winter:unit-test`).
- `winter help hub chunk` starts the selected hub client with `chunk --help`, and `winter help install` prints the
  launcher's own help (`winter:service-test`).
- With no home directory, workspace, or network, `help` and `context` still answer (`winter:manual`).
- The change carries a note (`winter:notes-owed`). People see it with the next launcher release.

## Out of scope

- Error form and the `variables` and `exit-codes` guides, in `conformance-check`.
