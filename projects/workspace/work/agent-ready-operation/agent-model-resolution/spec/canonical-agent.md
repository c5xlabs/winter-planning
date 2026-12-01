# Canonical agent

Which files of an extension are agents, how one is read, and the walk that every reader of known agents shares. The
extensions and `adopts` are [extension-set.md](../../extension-declarations/spec/extension-set.md); the manifest and its
`agents_dir` are [extension-manifest.md](../../extension-declarations/spec/extension-manifest.md). Its readers are this
epic's `winter agents` and override check, harness-projection's agent pass, which reads agents through `agents_root`,
`candidate_files`, and `read_agent` below, and its drift inspection, which reads the `known_agents` walk. Reference
locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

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

// crates/core/src/agent_models/yaml.rs — engineering:yaml-reading
// YamlValue: a YAML value as Parsing types it. YamlMapping: an ordered map whose keys are YamlValues, not strings:
// `on:` is the key true and `1:` the key 1, and keys compare as the reference's do, so true, 1, and 1.0 are one key
// The one reader: the frontmatter as Parsing, YAML, reads it. Unbuildable: a scalar its type cannot be built from,
// kept apart because the reference's commands fail on it differently (Parsing, YAML); Refused: every other refusal
pub enum YamlError { Refused(String), Unbuildable(String) }
pub fn read_yaml(text: &str) -> Result<YamlValue, YamlError>;

#[derive(Debug, thiserror::Error)]
pub enum ParseError {
    NoFrontmatter,
    Unclosed,
    Yaml { message: String },                  // YamlError::Refused's message, the library's own for a syntax error
    Unbuildable { message: String },           // YamlError::Unbuildable's; registered deviation, reference-crashes
    NotMapping { found: YamlType },            // null for an empty block
    NameType { found: YamlType },
    NameUnsafe { name: String },               // registered deviation, decision:agent-ready-operation/agent-names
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
pub enum SourceError {
    Read(std::io::Error),
    NotUtf8,                                   // registered deviation, decision:reference-crashes
    Parse(ParseError),
}

pub struct AgentsDirType { pub extension: String, pub found: ValueType }   // agents_dir declared, not a string
pub fn agents_root(files: &dyn ReadFiles, extension: &Extension, manifest: &ExtensionManifest)
    -> Result<Option<PathBuf>, AgentsDirType>;
pub fn candidate_files(files: &dyn ReadFiles, root: &Path) -> Vec<PathBuf>;
pub fn read_agent(files: &dyn ReadFiles, path: &Path) -> Result<CanonicalAgent, SourceError>;   // Reading, then parse
// The one read-only walk: winter agents, the override check, and workspace-diagnostics' agent probe read it.
// Adoption is extension-set.md's adopts(mode, e, Agents); no other gate.
// extensions: the callers pass set.extensions, filtered as their spec states, by reference
pub fn known_agents(files: &dyn ReadFiles, extensions: &[&Extension], mode: AdoptExtensions,
    on_unreadable: &mut dyn FnMut(&str, &Path, &SourceError),
    on_uncaught: &mut dyn FnMut(&Uncaught)) -> Vec<KnownAgent>;
// The extension-level failures the reference does not catch, each ending its command with a traceback; under
// decision:reference-crashes the walk reports them and skips the extension
pub enum Uncaught { HooksNotTable { extension: String }, AgentsDir(AgentsDirType) }
```

Every `pub` item of this Domain is `pub` inside its private module and re-exported by name from `lib.rs`, each module's
names on a `pub use` line of its own (`context/architecture/changes.md`, A domain module), so an entry is reachable, and
passes the gate, before the first reader in the library calls it.

## Interfaces

### Agent files

```text
# product:canonical-agent-input; reference: modules/workspace/agent_transform/agent_enumerator.py:62-88
agents_root   candidates: the manifest's agents_dir as declared, else "agents" then ".claude/agents";
              the first <source>/<candidate> that is a directory, symlinks followed; none -> None
              an agents_dir that is not a string -> AgentsDirType; each reader states what it does with it
candidate_files
              the entries of root, sorted by name, that are files with symlinks followed, whose name ends ".md"
              (case-sensitive) and is not "README.md"; nothing beneath a subdirectory
              a directory that cannot be listed -> no files, no message
stem          the file name without its last extension, as Python's Path.stem: "app-runner.md" -> "app-runner";
              a leading dot starts no extension, so ".md" is its own stem
```

### Reading

```text
# reference: core/internal/local_filesystem.py:39-41 (Path.read_text, universal newlines)
text          the file decoded as UTF-8, then "\r\n" and each lone "\r" replaced by "\n", before parse sees it
              a file that is not UTF-8 -> SourceError::NotUtf8, which every reader treats as it treats a Read error:
              the walk passes it to on_unreadable and goes on; the reference ends `winter agents` and `ws init` with
              an uncaught error (agent_enumerator.py:120-123 catches only read and parse errors), a registered
              deviation under decision:reference-crashes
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
                           0o17 stays a string; of any size, held exactly, as a Python int is: a YAML 1.1 int is
                           unbounded (engineering:yaml-reading)
                float      a dot is required: 1.0e+3 -> 1000.0, .inf, .nan; 1e3 stays a string
                timestamp  2024-01-01 is a date; with a time it is a timestamp
                merge      a "<<" key merges a mapping in; "<<" alone as a value is a Yaml error
              and its explicit standard tags: !!binary a byte string, decoded as Python's base64.decodebytes decodes
              it (a character outside the alphabet skipped, any other failure a Yaml error), !!set a set of its keys,
              !!omap and !!pairs a sequence of key and value pairs, !!str !!int !!float !!bool !!null !!seq !!map
              !!timestamp as named; any other tag is a Yaml error, as safe_load's constructor refuses it; so is a
              sequence or mapping used as a mapping key, which Python cannot hash; and so is an alias inside the node
              its anchor names, as a: &x [1, *x] (decision:agent-ready-operation/agent-model-resolution/recursive-values)
              a scalar its type cannot be built from, a date or time out of range (2024-02-30, 0000-01-01, an
              hour of 25) or a tagged value its tag cannot read (!!int x, !!float x, !!bool x, !!timestamp x) -> Unbuildable
              # registered deviation, decision:reference-crashes: the constructor raises an error other than a
              # YAMLError there, which canonical_parser.py:59-62 does not catch, ending winter agents and the
              # override check unhandled; in ws init the reference's per-repository backstop catches it
              # (init_service.py:322-333), which harness-projection's agent pass keeps
              a repeated key keeps its last value; a syntax error -> Yaml
top level     a mapping, else NotMapping (an empty frontmatter is null)
name          absent, or a value Python reads as false: null, "", 0, 0.0, false, an empty list, mapping, set, or
              byte string -> stem;
              a non-empty string -> it; anything else -> NameType       # "name: no" falls back to the stem
              the name so chosen, stem included, holding "/" or "\", or equal to "." or ".." -> NameUnsafe
              # decision:agent-ready-operation/agent-names; the reference writes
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
  m := manifest::load(files, e, e.manifest)
     Err HooksNotTable                                  -> on_uncaught(HooksNotTable); skipped
     any other Err                                      -> skipped, no message, as the reference catches it
  agents_root(e, m) None                                -> skipped
  agents_root(e, m) Err                                 -> on_uncaught(AgentsDir(cause)); skipped
                                                           # registered deviation, decision:reference-crashes: the
                                                           # reference ends winter agents and ws init unhandled
  for f in candidate_files: read_agent(f)
     Err                                                 -> on_unreadable(e.name, f, cause); skipped
                                                            # NotUtf8 is uncaught in the reference too; each reader
                                                            # states how its on_unreadable reports it
     Ok(agent)                                           -> KnownAgent { e.name, m.prefix, f, agent }
```

Two agents of one name are two `KnownAgent`s, in one extension or two: nothing here dedupes them, and only
`winter doctor` warns of a name repeated across extensions (`epic:agent-ready-operation/workspace-diagnostics`).
