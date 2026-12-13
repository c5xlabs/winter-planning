---
name: key-specs
external: github:paul-gross/winter#774
depends-on:
  - epic:workspace-dashboard/overview
---

# The key-spec grammar, its errors, and key text

Adds the parser that turns a `[keybindings]` spec and the leader into runtime.md's `Key`s, with nothing calling it yet.
Builds [key-specs.md](../spec/key-specs.md): Domain but `ConfigError::Leader`, Grammar, Parse errors, Keys, Matching's
`normalize`, Config values, and Key text, and the `dashboard/keymap/spec.rs` rows of [dispatch.md](../spec/dispatch.md),
System and Architecture changes. Serves the ordinary key, modifier chord, leader, and multi-key sequence forms of
`product:dashboard-keyboard-control`. Under `decision:reference-crashes` (a letter whose lowercase is several
characters), `decision:functional-parity` (wording, `<S-ß>`, and non-string values), and the Python predicates
`str.isspace` and `str.isalpha` the spec names. `Key`, `KeyCode`, and `Modifiers` are
`epic:workspace-dashboard/overview`'s.

## Change

- `crates/core/src/dashboard/keymap.rs` declares `spec`; `dashboard/keymap/spec.rs` holds `KeySpec`, `parse_leader`,
  `parse`, `spec_text`, `normalize`, and `key_text` as key-specs.md, Domain, gives them.
- `termination.rs` holds `KeySpecError` with the variants and messages of key-specs.md, Domain, each spec and name
  quoted with `repr`; `lib.rs` re-exports it on its `termination` line.
- `parse_leader` refuses an empty or whitespace-only leader (Python's `str.isspace`) and a `<leader>` inside it; `parse`
  checks in the order of Parse errors, expands `<leader>` to the leader's keys, and maps each form as Keys gives it, a
  group's letter base lowered and `<S-…x>` on a letter uppercased without shift, letters being Python's `str.isalpha`
  through `unicode-general-category`.
- `spec_text` renders each `ConfigValue` type as Config values gives it, with `float_repr` for a float.
- `key_text` writes the reference's glyphs and modifier prefixes, and a control char, a line feed included, as its caret
  or `\u{..}` name (key-specs.md, Key text).
- `crates/core/Cargo.toml` gains `unicode-general-category` 1; `context/architecture/structure.md` gains a
  `dashboard/keymap.rs` row that declares `spec` alone, the `dashboard/keymap/spec.rs` row, and the dependency row of
  dispatch.md, Architecture changes.
- `dashboard::keymap` carries a temporary `#[allow(dead_code, reason = "...")]`, the reason naming the keymap seam that
  lands before the session builds it, and the Lint attributes paragraph of `context/standards/rust.md` gains a sentence
  naming the `keymap` module's allowance and that `session-keymap` removes it, as it names `harness` and `scripts`.
- Nothing builds a `Keymap`; the session's dispatch is unchanged.

## Acceptance

- A unit test of `parse` with the leader `\`: `s`, `D`, `<C-s>`, `<A-s>` and `<M-s>`, `<S-s>`, `<C-A-s>`, `<S-A-s>`
  (`Char('S')` with alt), `<leader>S`, `gd`, `<C-x><C-s>`, `<C-S>` (`Char('s')` with ctrl), `<D>` (`Char('d')`), `<cr>`,
  `<Tab>`, `<space>`, a space and a tab character outside a group, `<f12>`, `<S-tab>` (`BackTab`), and `<<>` each give
  the keys of key-specs.md, Keys; a leader of two keys makes `<leader>x` three keys.
- A unit test of each parse error in the order of Parse errors: `""` and `"  "` are `Empty`; `>` is `UnexpectedClose`;
  `<C-s` is `Unclosed`; `<>` is `EmptyGroup`; `<C->`, `<->`, and `<C-->` are `MissingKey`; `<C-leader>` is
  `LeaderWithModifiers`; `<f13>` is `UnknownKeyName`; `<x-leader>` is `LeaderWithModifiers` before any modifier check;
  `<X-s>` is `UnknownModifier`; `<İ>` and `<C-İ>` are `Unlowerable`; each message quotes the spec as `repr` does.
- A unit test of `parse_leader`: `""`, `" "`, and `"\u{1c}"` are `EmptyLeader`; `<leader>` is `LeaderInLeader`;
  `<space>` and `ab` parse.
- A unit test of `parse`: `<S-ß>` is `Char('ß')`; `<Ⅰ>` (U+2160, not a letter to Python) is `Char('Ⅰ')`; `<S-1>` is
  `Char('1')` with shift.
- A unit test of `spec_text`: a string gives its value; `3` gives `"3"`; `0x10` gives `"16"`; `1.5` and `1e20` give
  Python's repr; `true` gives `"True"`; an array gives its TOML text.
- A unit test of `key_text`: `Enter` is `⏎`, `Up` with shift is `shift+↑`, Ctrl+K is `^k`, Ctrl+Alt+S is `alt+^s`,
  `Char(' ')` with ctrl is `^space`, `Char('\\')` is `\`, a line feed is `^J`, and `PageDown` is `pgdn`.
- A unit test of `normalize`: `Tab` with shift and `BackTab` with shift are `BackTab` without shift; `Char('a')` with
  ctrl is unchanged.
- `cargo test -p winter-workspace-dev` passes with the new modules and the dependency in `structure.md`.
- `cargo dev gate slice` exits 0 with the parser called by tests alone, under the module's allowance.

## Out of scope

- The action registry, resolution, and reports: `keymap-build`.
- Which keys the binary's terminal delivers on legacy and kitty-capable terminals: `epic:workspace-dashboard/overview`'s
  terminal; observed with this keymap by `keymap-topic-and-manual-check`.
