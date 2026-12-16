---
name: context-command
external: github:paul-gross/blizzard#2854
code:
  - blizzard/projects/fleet-cli-core/src/grammar.rs::run
  - blizzard/projects/fleet-cli-core/src/grammar.rs::dispatch
  - blizzard/tests/fleet-cli/inventory.py::reconcile
---

# Add offline context to both Rust Fleet clients

Build `product:blizzard-usage-context`, `product:context-navigation`, and `product:installed-context` through the shared
[local dispatch](../spec.md#system) and [CLI](../spec.md#interfaces) under `decision:winter-rebrand/context-entry`,
delivering `engineering:context-resource-boundary`, `engineering:context-package-proof`,
`engineering:context-usage-boundary`, and `engineering:context-markdown-source`. Establish the initial
`product:task-taxonomy` pages and workspace binding for `product:workspace-participation`, with the reusable validation
mechanism from `engineering:context-example-proof`.

## Change

- Register `context [TOPIC]` once in the shared Rust grammar. Handle it before tracing or role dispatch. Add the local
  command to both help listings without adding a Python counterpart or weakening the live command inventory.
- Ship authored `index.md`, `overview.md`, and `connection.md`, deriving their content from
  [the Markdown source contracts](../spec.md#markdown-sources). Include the workspace-owned binding/eager-entry example
  and missing-setup behavior in connection guidance; advertise only these included pages, without future-topic stubs.
- Compile and embed the [catalog](../spec.md#domain) from `.md` sources in both binaries per
  [packaging](../spec.md#packaging). Add isolated package and launcher probes for each role to `fleet-cli:full`.
- Add the shared [command-example validation](../spec.md#command-examples) that later topic sources use, checking
  exported argument/option metadata without executing mutation bodies or callbacks.

## Acceptance

- `fleet-cli:slice` checks help, omitted-topic/`index` equivalence, invalid inputs, unknown topics, Markdown output,
  actionable errors and empty stdout on refusal for both roles.
- `fleet-cli:bootstrap` uses a nested-topic fixture to serve the root and branch `index.md` bodies with their
  read-trigger routing and order. Leaves return only their own content; each alias identifies the same canonical page,
  without synthesizing a tree or concatenating descendant bodies.
- `fleet-cli:full` reads every topic with each packaged role alone, directly and through `winter`, outside the checkout
  without Python, networking, credentials or daemons. Verify invocation prefixes, source and binary version metadata and
  unchanged session and configuration locations.
- `fleet-cli:full` compares installed topic bodies with their authoritative Markdown, including headings, lists, and
  code fences. Rebuilding after a source edit updates the packaged content, without maintaining application string
  literals or relying on checkout-relative runtime files.
- `fleet-cli:bootstrap` pins overview/connection coverage, including components and roles, explicit hub/tenant/project
  selection, secure authentication, the CLI/hub version boundary, and workspace binding/eager-entry setup recovery.
- `fleet-cli:bootstrap` accepts the foundation's marked command forms and rejects unknown commands/options; syntax-only
  examples cannot invoke any callbacks, execute a mutation, or contact a service.
- `fleet-cli:slice` rejects unknown artifact names as topics and observes no requests on reads or refusals, both without
  worker identity and with tracing and worker credentials pointed at a scripted peer. Existing artifact and prompt
  command contracts remain unchanged.
- `fleet-cli:bootstrap` rejects duplicate addresses or alias/leaf collisions, missing resources or cues, missing
  directory indexes, unreachable topics, and dangling links.
- `fleet-cli:full` follows every advertised request and verifies that the live command inventory still matches Python.
