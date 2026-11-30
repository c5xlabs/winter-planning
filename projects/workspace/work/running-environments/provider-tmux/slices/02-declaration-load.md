---
name: declaration-load
external: github:paul-gross/winter#448
depends-on:
  - module-scaffold
---

# The shared `[[service]]` vocabulary and the tmux declaration loader

Adds `load` and its types to `services/tmux/declarations.rs`, and wires `declared` of `Tmux`, as
[service-declarations.md](../spec/service-declarations.md) gives them: `<root>/.winter/config/service-tmux/config.toml`
and its `config.local.toml` overlay read through `ReadFiles`, the Overlay merge, the Load faults in their order, and the
partition into `Declarations`. The loader is the first caller of the shared module, so this slice follows the rule of
service-declarations.md, Shared module: it adds `crates/core/src/services/declarations.rs` whole unless
`epic:running-environments/provider-process-compose` already has, and otherwise uses it, with its tests, unchanged.
Delivers the memory-mode bullet of `product:tmux-observation`: `log = "memory"` is refused under
`decision:running-environments/provider-tmux/log-mode-support`, a registered deviation. The `session_prefix` deprecation
warning is `decision:running-environments/provider-tmux/session-reconciliation`'s. Extension-contributed services are
not read, under `decision:builtin-service-providers`. Message wording is the binary's own
(`decision:functional-parity`), and file content both TOML libraries accept means the same declarations
(`decision:toml-parity`).

## Change

- When this slice adds the shared module: `services.rs` declares `declarations`; the module holds the whole Domain block
  of service-declarations.md, Shared module, its items `pub` and re-exported from `lib.rs` under the names that section
  gives; `context/architecture/structure.md` gains that section's row.
- `Declarations`, `LogConfig`, `ServiceDecl`, `PaneTarget`, `LogMode`, `DeclarationError`, `DeclarationFault`,
  `TargetWhy`, and `Field`, as the Domain blocks give them, every field constructed by `load`, which parses every key to
  check it. `[logs]` defaults are `10485760`, `5`, and `604800`. `Declarations`, `ServiceDecl`, `LogConfig`,
  `PaneTarget`, `LogMode`, `DeclarationError`, and `load` are first read by later slices, so each is `pub` and
  re-exported permanently with the `Tmux`/`tmux_` prefix, as sessions-and-launch.md, Visibility, gives; the payloads of
  `DeclarationError`, `DeclarationFault`, `TargetWhy`, and `Field`, are `pub` beside it and re-exported as
  `TmuxDeclarationFault`, `TmuxTargetWhy`, and `TmuxField`.
- `load(files, root, diagnostics)`: the committed file is required (`Missing`); an absent or empty overlay leaves the
  committed document as it is; each file is read whole, `Read`, `NotUtf8`, and `Toml` naming it, the committed file
  first.
- The merge: the alias rule runs over every entry of both documents first; the four top-level strings take the overlay's
  value; `[logs]` merges per key; `[[service]]` merges keyed by `name`, as Overlay merge gives it, with `env` merged per
  key and `health` and `startup` replaced whole; other overlay keys are not copied, and unknown keys are never a fault.
- The Load faults, steps 1 to 5 in order, the first reported, naming the merged entry. A boolean is never an integer or
  a float; `target` parts are trimmed and match `[+-]?[0-9]+` in `i64`; `""` reads as absent for `env_file` and both
  hooks; one leading `./` is removed from `cwd`.
- A valid `session_prefix` writes one warning through `diagnostics`: deprecated, set `service_prefix` instead.
- Services are partitioned by scope, each list in merged order.
- `captured` of Derived values (not interactive at launch, and `log == File`).
- A `DeclarationError` renders as the `ProviderFailure`, exit 1, that every action fails with: it names the file and the
  fault, and carries the guidance of the first row of [stop-and-recovery.md](../spec/stop-and-recovery.md), Recovery.
- `declared` loads and answers each workspace service as `DeclaredScope::Workspace`, then each project service as
  `DeclaredScope::Env`, in declaration order, with no tmux call; every other action still answers the not-built failure.
- `WINTER_SERVICE_MANIFEST` is not read, and `WINTER_EXT_CONFIG_DIR` does not relocate the directory.

## Acceptance

- When this slice adds the shared module, the unit tests of service-declarations.md, Shared module, acceptance list, all
  of them; when the module was already present, its file and tests are byte-equal to what they were before.
- Unit tests over `MemoryFiles`: no `config.toml` is `Missing`; no overlay, and an empty one, give the committed
  document; a file that is not UTF-8 is `NotUtf8` naming it; invalid TOML is `Toml` naming the file.
- Unit tests of the merge: an overlay entry replaces a committed service's `cmd` in place and keeps its position; an
  overlay `command` replaces a committed `cmd`; `env` keeps committed keys in place and appends new ones in overlay
  order; `health` is replaced whole; a new overlay entry is appended, and a later overlay entry of its name merges into
  it; an overlay entry without `scope` keeps the committed scope; `[logs]` merges per key.
- A unit test per `DeclarationFault` variant, and one where two faults in one document report the earlier in check
  order. `log = "memory"` is `LogMemory`; `retries = true` is `FieldType StartupRetries`; `target = "1_0.0"` is
  `TargetMalformed NotIntegers`; `target = " 1 . 2 "` loads as window 1, pane 2.
- Unit tests: `session_prefix = "x"` loads and writes one deprecation warning; `session_prefix = ""` is `SessionPrefix`;
  `cwd = "././api"` loads as `./api`.
- A unit test through `ServiceProvider`: `declared` lists workspace services, then project services, each in declaration
  order, and a `DeclarationError` fails it with exit 1.
- A unit test: the rendered failure has exit 1 and names the file, the fault, and the `list-sessions` guidance.
- `cargo dev gate slice` exits 0.

## Out of scope

- `validate`, the violations, and the static env-file parse: `declaration-violations`.
