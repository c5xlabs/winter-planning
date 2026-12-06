---
name: ignore-rules
external: github:paul-gross/winter#722
depends-on:
  - ignore-glob
  - epic:agent-ready-operation/executable-extensions
---

# Load `[lint.ignore]` rules and suppress the findings they match

Adds `IgnoreRule`, `Origin`, `IgnoreRule::label`, `Outcome`, `Exemptions`, `Exemptions::new`, and `Exemptions::apply` to
`lint/ignore.rs`, as [exemptions.md](../spec/exemptions.md), Domain, gives them, and builds its Apply, Repository rules,
Workspace rules, Values, and Labels sections. Delivers `product:quality-scoped-exemptions`: repository rules read from
the checkout being checked, workspace rules from `config.toml` with `config.local.toml` over it, `repos` and
`repo."<name>"` for repositories without a manifest, no suppression of a fileless finding, and suppression only after
the checks. Delivers the bad-declaration bullet of `product:quality-exemption-accountability` and the rule half of its
suppressed-findings bullet, each suppressed finding paired with the rule that matched it. Delivers the unusable-rule
half of `engineering:quality-exemption-safety`. Under
`decision:agent-ready-operation/context-quality/check-source-precedence` and
`decision:agent-ready-operation/context-quality/ignore-failure-severity`; a manifest that is not UTF-8, and a finding
whose `file` holds NUL, are registered deviations of `decision:reference-crashes`. The scope is `LintScope` of
`epic:agent-ready-operation/executable-extensions`; the patterns are `ignore-glob`'s. Nothing outside the tests calls
`apply` until `lint-run`.

## Change

- `apply` loads the repository rules of each scope path's nearest `winter-ext.toml` below the workspace root, then the
  workspace rules of the merged `config.toml` and `config.local.toml`, with their diagnostics in the order raised. With
  no rule every finding is kept.
- Each rule's glob compiles through `ignore-glob`. A `GlobError` drops the rule and adds one `warn`, its message
  `unusable glob in <label> — <cause>`.
- Each finding goes to the first live rule whose check matches and whose root holds the finding's resolved file with the
  glob matching its relative text, else it is kept. A finding without a file, or with a file holding NUL, is kept.
- Workspace `repos` and `repo."<name>"` rules bind to the checkouts the scope reaches within two components of the root;
  a declared name the scope does not reach gets no rule and no message. A name outside the declared project repositories
  is a `warn`, unless none is declared.
- Every diagnostic has source `core`, check `lint-ignore`, and the file and remediation of Values: `fail` for a file
  that cannot be read, `warn` for every other; diagnostics are reported after the kept findings and are never matched.
- The `lint/ignore.rs` row of `context/architecture/structure.md` gains `IgnoreRule`, `Origin`, `Outcome`, `Exemptions`,
  and the `config_file`, `config_merge`, `config_model`, `workspace_files`, and `checks` calls, toward lint.md's row.
- `lib.rs` re-exports `IgnoreRule`, `Origin`, `Outcome`, and `Exemptions` by name for the component tests, `Outcome` as
  `IgnoreOutcome`, since the facade already exports that name (lint.md, Domain), as `lint-scopes` does.

## Acceptance

- Component tests (`workspace:component-test`) over a fixture with projects `api` and `web` checked out under
  `projects/`, the scope `repo: api`, and `projects/api/winter-ext.toml` holding `[lint.ignore] paths = "fixtures/**"`
  and `[lint.ignore.checks] file-size = ["big/*.md"]`:
  - `projects/api/fixtures/a.md` of any check is ignored with the rule labelled
    `api [lint.ignore] paths = "fixtures/**"`;
  - `projects/api/big/x.md` of `file-size` is ignored with `api [lint.ignore.checks] file-size = "big/*.md"`, and of
    `extractability` is kept; `projects/api/big/sub/x.md` of `file-size` is kept;
  - a finding with no file, and one whose file holds NUL, are kept with a rule `paths = "**"` present.
- A component test of workspace rules: `[lint.ignore] repos = ["web"]` ignores a finding under `projects/web` with the
  label `workspace [lint.ignore] repos = "web"` in the scope `repo: web`;
  `[lint.ignore.repo."api".checks] file-size = ["x/**"]` ignores a `file-size` finding at `alpha/api/x/y.md` in the
  scope `env: alpha` with the label `workspace [lint.ignore.repo."api".checks] file-size = "x/**"`;
  `[lint.ignore] paths = "notes/*.md"` ignores `notes/a.md` under the root; a `config.local.toml` `[lint.ignore]`
  replaces the shared one whole.
- A component test: a repository rule and a workspace rule matching one finding pair it with the repository rule.
- Component tests of the workspace diagnostics, each a `warn` with source `core`, check `lint-ignore`, file
  `.winter/config.toml`, and the remediation
  `Fix the declaration or remove it. A rule winter cannot read suppresses
  nothing.`, also when declared in
  `config.local.toml`, and each suppressing nothing:

  | `config.toml` declares            | Message                                                                                  |
  | --------------------------------- | ---------------------------------------------------------------------------------------- |
  | `[lint] foo = 1`                  | `` unknown key `lint.foo` — expected one of `ignore`, `scripts` ``                       |
  | `[lint.ignore] bar = 1`           | `` unknown key `lint.ignore.bar` — expected one of `checks`, `paths`, `repo`, `repos` `` |
  | `[lint.ignore] paths = 1`         | `` `lint.ignore.paths` must be a glob or a list of globs ``                              |
  | `[lint.ignore] paths = ""`        | `` `lint.ignore.paths` contains an empty glob ``                                         |
  | `[lint.ignore] repos = ["ghost"]` | `` `lint.ignore.repos` names `ghost`, which is not a declared project repository ``      |

- Component tests of the other diagnostics, each with source `core` and check `lint-ignore`, and suppressing nothing:
  - `[lint.ignore] repos = "x"` in `projects/api/winter-ext.toml` gives the `warn`
    `` unknown key `lint.ignore.repos` — expected one of `checks`, `paths` `` with file `projects/api/winter-ext.toml`
    and the remediation `Fix the ignore declaration — as written it suppresses nothing.`; `lint = "x.sh"` gives nothing;
  - `paths = "[z-a]"` gives one `warn` starting `unusable glob in api [lint.ignore] paths = "[z-a]" —`, and the
    manifest's other rules still suppress;
  - a `projects/api/winter-ext.toml` that does not parse as TOML gives one `fail` starting
    `cannot read winter-ext.toml —`, and no rule from it, the reference's own path;
  - a `projects/api/winter-ext.toml` that is not UTF-8 gives one `fail` starting `cannot read winter-ext.toml —`, and no
    rule from it;
  - a `config.local.toml` that does not parse gives one `fail` starting `cannot read .winter/config.local.toml —`, and
    no workspace rule.
- A component test: the diagnostics follow the kept findings, and a rule `paths = "**"` matches none of them.
- Unit tests (`workspace:unit-test`) of `label` for a repository rule with and without a check and for a workspace rule
  of `repos`, of `repo."api"` with a check, and of `paths`.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The stale-rule warnings and their walk: `ignore-staleness`.
- The `ignored` count, the `Ignored` event, and `--show-ignored`: `lint-run` and `lint-command`.
