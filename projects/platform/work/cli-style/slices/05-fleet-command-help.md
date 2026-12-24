---
name: fleet-command-help
external: github:c5xlabs/winter-fleet#3026
depends-on:
  - fleet-help-groups
code:
  - winter-fleet/projects/fleet-cli-core/src/grammar.rs::help
  - winter-fleet/projects/fleet-cli-core/src/grammar.rs::usage
  - winter-fleet/projects/fleet-cli-core/src/grammar.rs::run
  - winter-fleet/tests/fleet-cli/inventory.py::check_leaf
---

# Lay out command help and errors in the shared form

Repository: `c5xlabs/winter-fleet`. The help of a single hub or runner command has Click's layout, lists no arguments,
writes defaults and variables into sentences, and never wraps. Usage errors put the reason last and suggest nothing.
Change the renderer, not the words: [One command](../spec.md#one-command) and [One error](../spec.md#one-error) show the
result. Delivers Fleet's part of `product:recover-from-a-mistake` and the layout of `product:use-the-command`.

## Change

- Help prints the summary, description, usage, `Arguments:`, `Options:`, `Target options:`, and `Examples:`, wrapped at
  100 columns. The table gains a description for an argument, examples, and a guide to point at, each optional here.
- `--tenant`, `--hub-url`, `--dir`, `--runner-url`, and `--runner` print under `Target options:` where they choose where
  the command acts.
- A default and a variable are printed from the table's data, and leave the sentences. A default the program applies in
  code, such as the hub's address, moves into the table.
- Values print as `<NAME>`. The common options take their fixed descriptions.
- Usage errors take the shared form and offer up to three close names for a command, option, choice, or guide. Other
  failures start with `error:` in lower case.
- Parsing, exit codes, streams, and requests stay the same.
- The Python comparison stops comparing help and the text of usage errors. It still compares that each refusal exits 2,
  prints nothing on stdout, and sends no request.

## Acceptance

- `hub chnk` prints the proposed error, and `hub chunk lst`, `hub chunk list --jsn`, and `hub context wrk` get a
  suggestion (`fleet-cli:bootstrap`).
- No help line passes 100 columns, and no description names a variable or a default (`fleet-cli:bootstrap`).
- Every refusal the Python comparison covers still matches in exit code, stdout, and requests (`fleet-cli:full`).
- No command line that parsed before is refused now, repeated and interleaved options included (`fleet-cli:full`).
- The change carries a note saying that error text changed and exit codes did not (`blizzard:change-notes`).

## Out of scope

- The wording of each command, in `fleet-help-text`.
