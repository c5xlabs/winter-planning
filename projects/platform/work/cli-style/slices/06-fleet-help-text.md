---
name: fleet-help-text
external: github:c5xlabs/winter-fleet#3027
depends-on:
  - conformance-check
  - fleet-command-help
code:
  - winter-fleet/projects/hub-cli/commands.json::commands
  - winter-fleet/projects/runner-cli/commands.json::commands
---

# Write the hub and runner help to the style

Repository: `c5xlabs/winter-fleet`. The shared layout is in place, but the words are still the Python clients': double
backticks around names, "mint" where a person would say "create", no description for any of the 224 arguments, and no
examples. Rewrite the text and turn on [the check](../spec.md#the-check). Completes `product:use-the-command` and
`product:guides-out-of-the-way` for Fleet.

## Change

- Every argument is described, and no text carries markup. `hub chunk ingest` reads as in
  [One command](../spec.md#one-command).
- Every command that `wctx:cli-examples` covers has an example, and a command with a guide points at it.
- Descriptions keep each refusal and each effect the present text states. The effect of one command is not restated on
  another.
- Add `context topics` and the `variables` and `exit-codes` guides for both roles. `variables` covers the tracing
  switches and gives the deprecated name of a variable only as a note.
- The check runs on both built clients as part of `./scripts/fleet-cli-check`, fetched at a pinned commit and digest.

## Acceptance

- Both clients pass the check with nothing skipped (`fleet-cli:full`).
- `variables` names every variable the clients read; a test compares it with the names in the source
  (`fleet-cli:bootstrap`).
- Every example names a real command and options, as the guides' examples already must (`fleet-cli:bootstrap`).
- A fresh agent given only `winter hub --help` finds, for five everyday tasks, the right command without opening a wrong
  one (`blizzard:manual-hub`).
- The change carries a note (`blizzard:change-notes`).
