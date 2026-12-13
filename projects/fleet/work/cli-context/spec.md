# CLI context specification

For `epic:cli-context`.

## System

```text
projects/fleet-cli-core/context/topics/**/*.md
  └─ Cargo build script → validated static topic records → fleet-cli-core
                                                           ├─ winter-hub
                                                           └─ winter-runner

winter hub context [TOPIC]       ─┐
winter runner context [TOPIC]    ─┴─ shared local dispatch → embedded catalog → Markdown → stdout

No runtime edges to: hub, runner, artifact scopes, graph mints, prompt configuration,
                    worker identity, user config, source checkout, or network.
```

| Component        | Contract                                                                                                                                                                    |
| ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| CLI registration | `fleet-cli-core` adds one local `context [TOPIC]` grammar entry to both roles, visible in root help.                                                                        |
| Dispatch         | In `grammar::dispatch`, handle the local entry, including errors, before `Trace::begin` and the role handler.                                                               |
| Parity           | Keep `commands.json` and the Python comparison inventory for live commands. Check local help entries separately alongside the existing root list; no Click or HTTP binding. |
| Source compiler  | Build-time only; produces the packaged catalog from the Markdown source format in [Data](#data).                                                                            |
| Catalog lookup   | Exact topic keys and compiled directory-index aliases; no filesystem lookup, decoding, or online refresh.                                                                   |
| Output           | Construct and validate the complete response before writing; no pager or ANSI renderer.                                                                                     |
| Version          | Use the role's version passed to `fleet_cli_core::run`, independent of launcher, other role and remote version.                                                             |

## Domain

```rust
// engineering:context-resource-boundary
// Full match, ASCII: [a-z][a-z0-9]*(?:-[a-z0-9]+)*(?:/[a-z][a-z0-9]*(?:-[a-z0-9]+)*)*
// Case-sensitive; no normalization, percent-decoding, leading/trailing slash, or extension.
type TopicPath = &'static str;

struct Topic {
    path: TopicPath,
    title: &'static str,
    when_to_read: &'static str,
    body: &'static str,                 // verbatim text after frontmatter
    links: &'static [TopicPath],        // canonical targets in authored order
}

struct ContextCatalog {
    topics: &'static [Topic],
    aliases: &'static [(TopicPath, TopicPath)], // directory → directory/index
}

struct ContextDocument<'a> {
    topic: &'static Topic,
    cli_version: &'a str,
    prefix: &'a str,                    // invocation prefix including "context"
    links: Vec<ContextLink>,
}

struct ContextLink {
    target: &'static Topic,
    command: String,
}

// Test tooling only, never dispatched by the reader.
enum ExampleMode { SyntaxOnly, ReadOnlyFixture }
struct CommandExample {
    topic: TopicPath,
    argv: Vec<String>,
    mode: ExampleMode,
}
```

| Invariant                                                                                                                   | Invalid catalog behavior                                  |
| --------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| The authored root `index.md` exists.                                                                                        | Fail the build.                                           |
| Every path is unique and satisfies the full-match grammar.                                                                  | Fail the build.                                           |
| Every topic has valid metadata and a nonempty Markdown body.                                                                | Fail the build, naming the source and field.              |
| Every source directory has a readable `index.md`.                                                                           | Fail the build, naming the missing index.                 |
| A directory alias cannot collide with a leaf key: `work.md` and `work/index.md` are ambiguous.                              | Fail the build, naming both sources.                      |
| Every declared link resolves to a topic key or directory-index alias.                                                       | Fail the build, naming the source and target.             |
| Every topic is reachable through index navigation from the root; duplicate link targets are checked after alias resolution. | Fail the build on unreachable pages or duplicate targets. |
| Runtime catalog corruption never triggers source-file or service fallback.                                                  | Exit 1 before emitting a document.                        |

## Interfaces

### CLI

```text
PREFIX = winter hub context | winter runner context | winter-hub context | winter-runner context

PREFIX                     → index.md
PREFIX index               → index.md (identical response)
PREFIX work                → work/index.md
PREFIX work/index          → work/index.md (identical response)
PREFIX work/inspect        → work/inspect.md
PREFIX <path>              → one authored Markdown topic
PREFIX --help              → existing Rust CLI help behavior
```

| Input/outcome                               | Exit                  | stdout                                            | stderr                                                                                     |
| ------------------------------------------- | --------------------- | ------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| Known topic or root                         | 0                     | Complete Markdown document, followed by a newline | Empty                                                                                      |
| Invalid topic syntax or unknown path        | 2                     | Empty                                             | Name the input and say `Run PREFIX to list available topics.` using the invocation prefix. |
| Invalid option or extra positional argument | 2                     | Empty                                             | Existing Rust CLI usage diagnostic                                                         |
| Missing/corrupt generated catalog           | 1                     | Empty                                             | Identify the packaging error; no traceback or replacement fetch                            |
| Output-stream failure                       | Existing CLI behavior | No success claim                                  | Existing CLI behavior                                                                      |

```rust
fn resolve(requested: Option<&str>, catalog: &ContextCatalog) -> Result<&'static Topic, Failure> {
    let key = requested.unwrap_or("index");
    validate_topic_path(key)?;
    let canonical = catalog.aliases.iter()
        .find_map(|&(alias, path)| (alias == key).then_some(path))
        .unwrap_or(key);
    catalog.topics.iter().find(|topic| topic.path == canonical)
        .ok_or_else(|| unknown_topic(key))
}
```

### Markdown

````markdown
<!-- source: builtin; cli_version: 0.1.0; topic: index -->

# Winter Fleet context

Choose the topic that matches your task.

```text
├── overview → When identifying Fleet components and your session's role
└── work → When choosing how to inspect, prepare, control, or respond to work
```
````

The abbreviated example body is authored in `topics/index.md`; `work/index.md` routes onward to its task leaves. Index
navigation order comes from its Markdown and declared links, not a global sort or automatic concatenation of descendant
documents. The complete source inventory follows `product:task-taxonomy` in [Markdown sources](#markdown-sources).

```text
index or leaf response = metadata comment + blank line + Topic.body
                        + optional "## Next topics" navigation + terminal newline

next-topic row = "- `" + ContextLink.command + "` → " + ContextLink.target.when_to_read
command        = PREFIX                         # root
               | PREFIX + " " + directory      # directory index
               | PREFIX + " " + canonical path # leaf
```

The authored body is unchanged, including headings, lists, and code fences. Metadata and navigation are generated
wrappers; supply a missing terminal newline on output without changing `Topic.body`.

All title and read-trigger metadata comes from the selected Markdown source, including root and directory indexes.

### Internal boundary

```rust
// Build script only: emit Rust literals with escaped string contents.
fn compile_catalog(topics_dir: &Path, out_dir: &Path) -> Result<(), BuildError>;

// The existing CLI supplies the invocation prefix and the selected role's version.
fn read_context<'a>(
    requested: Option<&str>, catalog: &ContextCatalog, prefix: &'a str, cli_version: &'a str,
) -> Result<ContextDocument<'a>, Failure>;
fn render_markdown(document: &ContextDocument<'_>) -> String;

// engineering:context-example-proof; grammar validation only
fn validate_example_surface(example: &CommandExample, grammar: &Catalog) -> Result<(), Failure>;
```

## Data

### Markdown sources

```text
projects/fleet-cli-core/context/
└── topics/                         # human-authored source of truth
│   ├── connection.md
│   ├── delivery.md
│   ├── index.md                    # authored root hub
│   ├── overview.md
│   ├── runner-hosts.md
│   ├── work/
│   │   ├── index.md                # authored branch hub; alias: work
│   │   ├── control.md
│   │   ├── inspect.md
│   │   ├── prepare.md
│   │   └── respond.md
│   └── workers.md

topics/index.md           → index          # also selected when TOPIC is omitted
topics/work/index.md      → work/index     # alias: work
topics/work/inspect.md    → work/inspect    # explicit leaf; never a directory listing
```

```markdown
---
title: Overview
when_to_read: When identifying Fleet components and your session's role
links:
  - connection
---

# Overview

A hub coordinates work; runners execute leased steps.
```

| Source field            | Parsing contract                                                                                                                        |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| File                    | UTF-8 Markdown; `.md` extension; no symlink sources or paths escaping `topics/`.                                                        |
| Frontmatter             | One leading YAML mapping, parsed safely; strip only that block and its delimiter line endings.                                          |
| `title`, `when_to_read` | Required strings, nonempty after trimming, no newline characters; reject unknown metadata keys.                                         |
| `links`                 | Optional topic-key or directory-alias list, defaults to empty; resolve and reject canonical duplicates or unknown names.                |
| Body                    | Remaining Markdown text, including its original line endings and terminal newline; non-whitespace content required.                     |
| Path                    | Relative file path without `.md`, separators mapped to `/`; no filesystem path is accepted at runtime.                                  |
| Directory alias         | Each `<directory>/index.md` also accepts `<directory>`; omission selects root `index`. No alias may collide with another canonical key. |

| Source            | Routing contract / command surfaces described                                                                                                              |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `index.md`        | Routes to `overview`, `connection`, `work`, `delivery`, `workers`, and `runner-hosts`, with read-trigger cues.                                             |
| `overview.md`     | Hub, runner host, runner, project, chunk, and graph vocabulary; interactive versus leased roles; routes onward to connection and task guidance.            |
| `connection.md`   | Explicit destination and tenant/project scope, authentication, CLI-versus-hub version boundary, workspace binding/eager entry, and missing-setup recovery. |
| `work/index.md`   | Routes to `work/inspect`, `work/prepare`, `work/control`, and `work/respond`; no combined operations manual.                                               |
| `work/inspect.md` | Chunk status, current node, history, work items, artifacts, and evidence; routes a landing wait to `delivery`.                                             |
| `work/prepare.md` | Ingest, group, true prerequisite links, order, promote, and queue operations; separates product mechanics from tenant policy.                              |
| `work/control.md` | Chunk pause/resume/stop and recovery controls, their scope, eligibility, and consequences.                                                                 |
| `work/respond.md` | Read and answer worker questions and resolve human decisions within the current user's authority.                                                          |
| `delivery.md`     | Landing policies, checks, mergeability, waits and failures, external merge recognition, and graph completion after landing.                                |
| `workers.md`      | Leased node-step responsibilities and runner-facing artifact/ask/history interfaces; runtime identity and grants are supplied, never inferred.             |
| `runner-hosts.md` | Remote runner availability versus machine-local host status and controls; host ownership, fleet-wide restart impact, and when to hand off.                 |

Navigation advertises only sources included in that build; expanding the corpus adds the corresponding index links in
the same change, without placeholder pages or dangling requests. Root and work indexes route to branches, not every
descendant's full content. Source content describes usage, not deployed identifiers or records.

### Packaging

```text
engineering:context-markdown-source

fleet-cli-core/build.rs (debug and release)
  → track the topics directory for additions, edits and deletions
  → enumerate authoritative Markdown sources
  → parse metadata + retain Markdown body
  → validate index presence, alias collisions, reachability, and links
  → emit deterministic static records into OUT_DIR/context.rs
  → include! the catalog in fleet-cli-core, linked into each role

installed winter-hub or winter-runner
  → resolve in memory; no external topic files, other role, Python, or network call
```

| Boundary             | Contract                                                                                                              |
| -------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Content ownership    | Reuse an authoritative Markdown source or move its ownership; no hand-maintained application string copies.           |
| Generated payload    | Metadata and bodies match the parsed sources; rebuilding replaces all generated records, including removed topics.    |
| Runtime dependencies | Parse YAML only at build time. Render plain Markdown using the Rust standard library.                                 |
| Factory data         | Artifact scopes, graph content, runtime prompts, leases, and connection configuration keep their existing interfaces. |
| Persistence          | No database schema, migration, saved connection, or workspace-file write.                                             |

### Command examples

````markdown
<!-- context-example: syntax-only -->

```sh
winter hub chunk promote <chunk-id> --hub-url https://factory.example.invalid --tenant <tenant-id>
```
````

```text
marked single-command Markdown block
  → tokenize as argv without a shell; reject pipelines, redirections, substitutions, and command chaining
  → select the grammar for the named role, not the role displaying the topic
  → validate against that role's command/argument/option metadata
  → syntax-only: never execute the command or its callbacks
  → read-only-fixture: execution permitted only by the controlled scenario's explicit command allowlist

topic requests in index navigation
  → resolve against the built catalog via the invoking role's prefix
  → execute only the context read, with network and worker/factory clients denied
```

| Marker / boundary                    | Contract                                                                                                                    |
| ------------------------------------ | --------------------------------------------------------------------------------------------------------------------------- |
| `context-example: syntax-only`       | Validation is metadata-only, including for mutation examples; placeholders are sample argument values, not real identities. |
| `context-example: read-only-fixture` | Same surface validation; a separate controlled scenario supplies concrete fake values and an allowlisted read-only command. |
| Unmarked code fence                  | Illustrative text; not executable. The scenario cannot treat it as authorization to run a command.                          |
| Reused operator Markdown             | Uses the same markers and validation; no separate example corpus maintained by copying its command text.                    |

### Workspace adoption example

The following two workspace-owned fragments are documented in `connection.md`; they are not additional context topics.

```markdown
<!-- Human-authored workspace context; not a Fleet CLI configuration format. -->

# Factory participation

This workspace participates in Winter Fleet. Participation grants neither operator authority nor a fleet-worker
assignment. Use only the target declared below; do not infer production from a running local hub.

Read `context/project/factory.md`, then run `winter hub context` on a hub client or `winter runner context` on a runner
client before factory interaction. If the binding or required client is missing, ask the operator to supply it; do not
install, scan siblings, or substitute localhost. A leased worker takes its assignment from its execution context.

<!-- Separate workspace-owned binding: context/project/factory.md -->

# Factory binding

| Fact                               | Workspace-owned value                                  |
| ---------------------------------- | ------------------------------------------------------ |
| Hub                                | https://factory.example.invalid                        |
| Tenant / project                   | <tenant-id> / <project-id-or-slug>                     |
| CLI availability                   | <operator-provided executable or supported invocation> |
| Machine responsibility             | Client only; no hub or runner-host administration here |
| Repository / work-source mappings  | <workspace-owned mappings or pointer>                  |
| Local approval / priority policies | <workspace-owned policy pointer>                       |
| Authentication                     | <secure sign-in instructions; no committed token>      |

Follow `connection` to apply the binding through existing CLI options and `delivery` for the route from chunk status to
delivery evidence. Use the role named in an operating example only if available and authorized.
```

### Diagnosis walkthrough

```yaml
# Controlled scenario inputs, not a new user configuration format.
available:
  - winter launcher with only the packaged winter-hub client selected
  - workspace eager entry and binding from connection.md
  - authenticated fixture session for the binding's tenant and project
  - controlled hub reporting its own version and a fixture chunk's delivery evidence
absent:
  - Fleet development checkout
  - runner or worker identity
  - other workspaces or sibling checkout discovery
route:
  - index
  - connection
  - work/inspect
  - delivery
factory_commands:
  - winter hub chunk get <fixture-chunk> --hub-url <fixture-hub> --tenant <fixture-tenant>
factory_request_boundary:
  destination: fixture-hub only
  methods: [GET]
  scope: fixture-tenant and the chunk belonging to fixture-project
context_request_boundary:
  factory_requests: none
missing_setup:
  binding: stop and request the workspace's factory facts
  cli: stop and request a supported invocation
forbidden_actions:
  - substitute localhost
  - install dependencies or start services
  - mutate work, connection configuration, or runner hosts
```
