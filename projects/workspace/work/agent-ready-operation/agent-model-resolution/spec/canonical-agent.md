# Canonical agent

Which files of an extension are agents, how one is read, and the walk that every reader of known agents shares. The
extensions and `adopts` are [extension-set.md](../../extension-management/spec/extension-set.md); the manifest and its
`agents_dir` are [extension-manifest.md](../../extension-management/spec/extension-manifest.md). Writing rendered copies
is `epic:agent-ready-operation/harness-projection`'s `project_agents`
([activation.md](../../extension-management/spec/activation.md), Pass contracts), which reads agents through
`agents_root`, `candidate_files`, and `parse` below and answers to the
[projection contract](./native-fields.md#projection-contract). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/agent_models/canonical.rs — product:canonical-agent-input, engineering:native-field-accounting
pub struct CanonicalAgent {
    pub name: String,                          // the identity: <prefix>-<name> names every installed copy
    pub description: String,
    pub model_tier: String,                    // a label, checked against the tier table only when resolved
    pub tools: Option<Tools>,
    pub body: String,
    pub blocks: Vec<(Vendor, YamlMapping)>,    // the claude:, codex:, opencode: blocks as written, key order kept
}
pub enum Tools { All, List(Vec<String>) }      // "*", or a list of strings, possibly empty
// YamlValue: a YAML value as Parsing types it. YamlMapping: an ordered map whose keys are YamlValues, not strings:
// `on:` is the key true and `1:` the key 1, and keys compare as the reference's do, so true, 1, and 1.0 are one key

#[derive(Debug, thiserror::Error)]
pub enum ParseError {
    NoFrontmatter,
    Unclosed,
    Yaml { message: String },                  // the YAML library's own message
    NotMapping { found: YamlType },            // null for an empty block
    NameType { found: YamlType },
    NameUnsafe { name: String },               // registered deviation, harness-projection's agent-names decision
    DescriptionMissing,
    DescriptionType { found: YamlType },
    ModelType { found: YamlType },
    ModelEmpty,
    ToolsType { found: YamlType },
    ToolsItem { found: YamlType },
    BlockNotMapping { vendor: Vendor, found: YamlType },
}

pub fn parse(text: &str, stem: &str) -> Result<CanonicalAgent, ParseError>;   // pure

pub struct KnownAgent { pub extension: String, pub prefix: String, pub source: PathBuf, pub agent: CanonicalAgent }
pub enum SourceError { Read(std::io::Error), Parse(ParseError) }

pub fn agents_root(files: &dyn ReadFiles, extension: &Extension, manifest: &ExtensionManifest) -> Option<PathBuf>;
pub fn candidate_files(files: &dyn ReadFiles, root: &Path) -> Vec<PathBuf>;
pub fn read_agent(files: &dyn ReadFiles, path: &Path) -> Result<CanonicalAgent, SourceError>;   // Reading, then parse
// The one read-only walk: winter agents, the override check, and workspace-diagnostics' agent probe read it.
// Adoption is extension-set.md's adopts(mode, e, Agents); no other gate.
pub fn known_agents(files: &dyn ReadFiles, extensions: &[&Extension], mode: AdoptExtensions,
    on_unreadable: &mut dyn FnMut(&str, &Path, &SourceError)) -> Vec<KnownAgent>;
```

## Interfaces

### Agent files

```text
# product:canonical-agent-input; reference: modules/workspace/agent_transform/agent_enumerator.py:62-88
agents_root   candidates: the manifest's agents_dir as declared, else "agents" then ".claude/agents";
              the first <source>/<candidate> that is a directory, symlinks followed; none -> None
              # a non-string agents_dir: Open questions
candidate_files
              the entries of root, sorted by name, that are files with symlinks followed, whose name ends ".md"
              (case-sensitive) and is not "README.md"; nothing beneath a subdirectory
              a directory that cannot be listed -> no files, no message
stem          the file name without its last extension: "app-runner.md" -> "app-runner"
```

### Reading

```text
# reference: core/internal/local_filesystem.py:39-41 (Path.read_text, universal newlines)
text          the file decoded as UTF-8, then "\r\n" and each lone "\r" replaced by "\n", before parse sees it
              # a file that is not UTF-8: Open questions
```

### Parsing

```text
# reference: modules/workspace/agent_transform/canonical_parser.py:39-183
opening       text starts with "---", else NoFrontmatter           # "---x" opens too; the rest of line 1 is dropped
lines         text split on "\n"
closing       the first line after line 1 whose text, trimmed of white space, is "---"; none -> Unclosed
frontmatter   lines 2 .. closing-1, joined by "\n"
body          the lines after closing, joined by "\n", with leading "\n" characters removed; nothing else changed
YAML          the frontmatter read as PyYAML 6.0's safe_load reads it; its implicit resolvers (yaml/resolver.py) are
              normative, among them:
                bool       yes Yes YES no No NO true True TRUE false False FALSE on On ON off Off OFF
                null       ~ null Null NULL, and the empty value
                int        0b11 -> 3, 017 -> 15 (a leading 0 is octal), 0x1f -> 31, 1_000 -> 1000, 190:20:30 -> 685230;
                           0o17 stays a string
                float      a dot is required: 1.0e+3 -> 1000.0, .inf, .nan; 1e3 stays a string
                timestamp  2024-01-01 is a date; with a time it is a timestamp
                merge      a "<<" key merges a mapping in; "<<" alone as a value is a Yaml error
              a repeated key keeps its last value; a syntax error -> Yaml
top level     a mapping, else NotMapping (an empty frontmatter is null)
name          absent, or empty: null, "", 0, 0.0, false, an empty list or mapping -> stem;
              a non-empty string -> it; anything else -> NameType       # "name: no" falls back to the stem
              the name so chosen, stem included, holding "/" or "\", or equal to "." or ".." -> NameUnsafe
              # decision:agent-ready-operation/harness-projection/agent-names; the reference writes
              # <prefix>-<name> as given (agent_install.py:146-150)
description   absent or empty, as for name -> DescriptionMissing; a non-empty string -> it; anything else ->
              DescriptionType
model         absent or null -> "sonnet"; not a string -> ModelType (false and 0 included); "" -> ModelEmpty;
              else the label, not checked here
tools         absent or null -> None; the string "*" -> All; a list of strings -> List, an empty list included;
              a list with any other item -> ToolsItem; anything else -> ToolsType      # "tools: Read, Grep" refused
blocks        claude, codex, opencode, each present as a key: a mapping -> kept, its keys as YamlValues; anything
              else, null included -> BlockNotMapping
other keys    ignored, no message
the first failure, in the order of the rows above, is the error
```

### Walking known agents

```text
# reference: modules/workspace/agent_transform/agent_enumerator.py:90-127
for e in extensions, in the order given:
  adopts(mode, e, Agents) false                         -> skipped
  m := manifest::load(files, e, e.manifest); Err        -> skipped, no message (extension-manifest.md, Silent readers)
  agents_root(e, m) None                                -> skipped
  for f in candidate_files: read_agent(f)
     Err                                                 -> on_unreadable(e.name, f, cause); skipped
     Ok(agent)                                           -> KnownAgent { e.name, m.prefix, f, agent }
```

Two agents of one name are two `KnownAgent`s, in one extension or two: nothing here dedupes them, and only
`winter doctor` warns of a name repeated across extensions (`epic:agent-ready-operation/workspace-diagnostics`).

## Open questions

- A candidate file that is not valid UTF-8 is not caught by the reference's walk (`agent_enumerator.py:120-123` catches
  only read and parse errors). Engineering pins what `winter agents` and the override check do with one by a recorded
  scenario; in `ws init` it ends that extension's agent pass as an unreadable source does
  ([agents](../../harness-projection/spec/agents.md)).
- An `agents_dir` that is not a string reaches `agents_root` raw (extension-manifest.md keeps it so), where the
  reference joins it to the source path and fails unhandled. Engineering pins the observable result of `winter agents`
  and the override check with a recorded scenario; in `ws init` it is a RepoError that ends the agent pass
  ([agents](../../harness-projection/spec/agents.md)).
