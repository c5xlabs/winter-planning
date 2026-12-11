# Borrowed results

Steps 6, 8, and 9 of [doctor.md](./doctor.md), Run order (`engineering:health-shared-judgement`): the mapping of each
owner's values into `checks::ProbeResult`, and the adoption gate. Steps 4 and 5 already answer `ProbeResult`s
([invocation-contract.md](../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md),
Check results).

| Owner                                                                                                                                  | What doctor takes                                                                                         |
| -------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| [provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md), Doctor             | `services::doctor_checks`: position, sources, the removed-layout, `configuration`, and `providers` checks |
| [drift.md](../../../../delivered/agent-ready-operation/harness-projection/spec/drift.md)                                               | `skill_drift`, `agent_drift`, `DriftError`, and their Probe rows: name, status, message                   |
| [canonical-agent.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/canonical-agent.md), Walking known agents | `known_agents` and its two callbacks                                                                      |
| [resolution.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/resolution.md)                                 | `DeclaredOverride`, and what an override naming no known agent is                                         |

## Domain

```rust
// crates/core/src/doctor/borrowed.rs — product:workspace-health-inventory, engineering:health-shared-judgement
// Stands on services::doctor_checks, SourcedCheck, DispatchPorts; harness::drift::skill_drift, SkillDrift, DriftError;
// agent_models::canonical::known_agents, KnownAgent, SourceError, Uncaught. agent_drift, AgentDrift, and
// DriftError::AgentNotUtf8 are drift.md's, built by harness-projection. services::CheckStatus is checks::CheckStatus.
// The harness labels of the rows, claude-code, codex, and opencode, are this file's own mapping of config_model::Vendor:
// no delivered function names a Vendor so, and the `claude` of `winter agents` is not reused.
pub(super) fn providers(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>) -> Vec<ProbeResult>;
pub(super) fn skills(files: &dyn ReadFiles, workspace: &Workspace, set: &ExtensionSet) -> Vec<ProbeResult>;
// Empty under adopt_extensions = "none", with no walk made.
pub(super) fn agents(files: &dyn ReadFiles, workspace: &Workspace, set: &ExtensionSet,
    diagnostics: &mut Diagnostics<'_>) -> Vec<ProbeResult>;
```

## Interfaces

### Adoption gate

```text
# reference: modules/doctor/extension_probe_service.py:42-68; skill_probe_service.py:64-76; agent_probe_service.py:83-95
under adopt_extensions = "none"
  providers (step 6)                          run: built into the binary, no extension behind them
  workspace skill rows                        run
  extension skill rows; their skill source rows   none: skill_drift returns the workspace scope alone
  every agent row, uniqueness and overrides included   none; known_agents is not called
otherwise                                     every row below; the extensions are set.extensions, each gated by
                                              its owner's adopts(mode, e, Skills | Agents)
```

### Providers

```text
# reference: modules/doctor/doctor_service.py:84-87,104-106
per SourcedCheck { source, check } of doctor_checks(ports, diagnostics), in the order returned:
  ProbeResult { source: source.to_owned(), name: check.name.to_owned(), status: check.status,
                message: check.message.unwrap_or_default(), remediation: check.remediation }
```

### Skills

```text
# reference: modules/doctor/skill_probe_service.py:64-76,107-154,176-232
(drifts, errors) := skill_drift(files, workspace, set)
per SkillDrift, in the order returned (workspace scope of the three harnesses, then the extension scope of the three):
  the row of drift.md, Probe rows; source "skills"
  remediation   Workspace with issues    "Run `winter ws init` to sync workspace skill projections."   (:147)
                Extensions with issues   "Run `winter ws init` to sync skill projections."             (:219)
                no issue                 none
then per DriftError of errors, in order: the drift.md row "skill source: <…>", warn, message the error's text,
  no remediation; SkillsDirType names the extension, SkillNotUtf8 and SkillUnreadable the path relative to <root>
  (workspace.root), whole when outside it
  # registered deviation, decision:agent-ready-operation/harness-projection/crash-reports (drift.md, Domain)
  # the label's path form: drift.md, Probe rows, leaves it open, and the reference writes no row (it crashes)
```

### Agents

```text
# reference: modules/doctor/agent_probe_service.py:83-197;
#            modules/workspace/agent_transform/agent_copy_inspector.py:44-45,93-121
mode "none"  -> no row
known := known_agents(files, &set.extensions by reference, all of them, mode, on_unreadable, on_uncaught)
         # once per run; every row below reads it
  kept: one RefCell<Vec<_>> both callbacks push to, so AgentNotUtf8 and AgentsDir keep walk order
  on_unreadable(e, f, SourceError::NotUtf8) -> kept as DriftError::AgentNotUtf8 { extension: e, path: f }
  on_unreadable(e, f, any other cause)      -> diagnostics::record, Level::Warning, origin "doctor",
                                               only_when_switched: false:
                                               "agent copy inspector: <e> — could not read or parse <file name of f>:
                                               <cause>"; the file is skipped, so its copies read as Orphaned
  on_uncaught(Uncaught::AgentsDir(t))       -> kept, for an "agent source: <extension>" fail row below
  on_uncaught(Uncaught::HooksNotTable)      -> nothing: step 5's manifest fail already names that extension
                                               (crates/core/src/checks/probes.rs;
                                               modules/workspace/extension_manifest.py:325-326)
drifts := agent_drift(files, workspace, set, &known)
rows, source "agents":
  per AgentDrift, in the order returned (claude-code, codex, opencode):
    "agent copies: <v>", drift.md's row; remediation with issues "Run `winter ws init` to sync agent copies." (:167)
    then per failure, in drift.md's order: "agent tier: <v>", warn, message the AgentError's text, remediation
      "Fix the model tier in the agent's frontmatter or add the missing tier/vendor mapping in [model_tiers]."
      (:186-194)
  "agent names: uniqueness"           below
  "agent model overrides: targets"    below
  per AgentNotUtf8 or AgentsDir kept, in walk order: "agent source: <extension>", message the error's text,
    no remediation; the reference's walk catches neither (canonical-agent.md, Reading)
    AgentNotUtf8   warn   # registered deviation, decision:agent-ready-operation/harness-projection/crash-reports
    AgentsDir      fail   # registered deviation, decision:reference-crashes, as engineering:health-result-isolation
                          # gives: modules/workspace/agent_transform/agent_enumerator.py:65 raises TypeError
                          # before any agent row
```

### Agent names

```text
# reference: modules/doctor/agent_probe_service.py:235-271; canonical-agent.md: only doctor warns of a repeated name
group known by agent.name; a collision is a name two or more KnownAgents carry, in one extension or in several
none   -> pass, message "all canonical agent names are unique across extensions"
some   -> warn, one row: per collision, by name ascending code point,
          "name '<name>' claimed by: <the distinct prefixes of its KnownAgents, ascending, joined ", ">"",
          joined "; "               # a name repeated inside one extension lists its one prefix
          remediation "Rename the agent in one of the conflicting extensions to avoid Claude name collision."
```

### Override targets

```text
# reference: modules/doctor/agent_probe_service.py:275-316
overrides := workspace.config.agent_model_overrides; empty -> no row, nothing read
known names := { k.agent.name for k in known }
unknown := the overrides' agent names not in known names, ascending code point
none   -> pass, message "all <overrides.len()> override(s) target known agents"
some   -> warn, message "unknown agent '<a>'" per name, joined "; ",
          remediation "Remove or correct the [agent_model_overrides] entries in .winter/config.toml or
          config.local.toml that reference unknown agent names."
```

Not `agent_models::overrides::check_overrides`, `ws init`'s step: doctor passes every member of `set.extensions`, as the
reference passes `get_extension_repos()` (`modules/doctor/doctor_service.py:84,99-102`), and writes no row under "none".
