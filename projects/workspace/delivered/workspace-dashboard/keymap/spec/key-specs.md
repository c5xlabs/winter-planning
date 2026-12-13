# Key specs

The key-spec grammar of `[keybindings]`: how a written spec and the leader parse into runtime.md's `Key`s, the parse
errors, how a `[keybindings.bindings]` value becomes a spec, how a key matches, and the text of a key in the footer and
the reports. The actions a spec binds are [actions.md](./actions.md); resolution, reports, and the chord engine are
[dispatch.md](./dispatch.md). `Key`, `KeyCode`, and `Modifiers` are [runtime.md](../../overview/spec/runtime.md),
Domain. `Keybindings` and its load rules are the `keybindings` rows of
[configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md),
Tables, and its type is
[discovery-and-loading.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/discovery-and-loading.md),
which leaves rendering a value as a key spec to this epic. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of the `winter-dev` repository at `6c2eca0`; "KB" is `modules/tui/keybindings/`.
Textual locations are of Textual 8.2.4, the version the reference's `uv.lock` holds. Message wording is the binary's own
(`decision:functional-parity`).

## Domain

```rust
// crates/core/src/dashboard/keymap/spec.rs — product:dashboard-keyboard-control
/// A parsed key spec: one key, or a sequence of two keys or more, each normalized (Matching).
pub(crate) struct KeySpec { pub keys: Vec<Key> }                       // never empty
/// The leader's keys: `leader` checked for emptiness, then parsed with `<leader>` refused.
pub(crate) fn parse_leader(leader: &str) -> Result<Vec<Key>, KeySpecError>;
/// `spec` with `<leader>` expanded to `leader`, the parsed leader.
pub(crate) fn parse(spec: &str, leader: &[Key]) -> Result<KeySpec, KeySpecError>;
/// The key spec a `[keybindings.bindings]` value stands for (Config values).
pub(crate) fn spec_text(value: &ConfigValue) -> String;
/// A key as it is matched (Matching); applied to every parsed key and to every key fed to the keymap.
pub(crate) fn normalize(key: Key) -> Key;
/// The text of one key in the footer's natives (runtime.md, KeyDispatch::natives) and the collision report.
pub(crate) fn key_text(key: &Key) -> String;
// Key, KeyCode, and Modifiers derive Clone, Copy, PartialEq, Eq, and Hash: the chord engine keys maps by them.
```

```rust
// crates/core/src/termination.rs — pub, on the termination line of lib.rs; reference: KB/keyspec.py:94-193
#[derive(Debug, thiserror::Error)]
pub enum KeySpecError {
    #[error("empty leader key")] EmptyLeader,
    #[error("empty key spec")] Empty,
    #[error("unclosed '<' in {}", repr(.spec))] Unclosed { spec: String },
    #[error("empty '<>' group in {}", repr(.spec))] EmptyGroup { spec: String },
    #[error("unexpected '>' in {}", repr(.spec))] UnexpectedClose { spec: String },
    #[error("leader key may not contain <leader>")] LeaderInLeader,
    #[error("<leader> may not be combined with modifiers")] LeaderWithModifiers,
    #[error("missing key after modifier in {}", repr(.spec))] MissingKey { spec: String },
    #[error("unknown key name {} in {}", repr(.name), repr(.spec))] UnknownKeyName { name: String, spec: String },
    #[error("unknown modifier {} in {}", repr(.modifier), repr(.spec))]
    UnknownModifier { modifier: String, spec: String },
    #[error("key {} has no one-character lowercase in {}", repr(.name), repr(.spec))]
    Unlowerable { name: String, spec: String },              // decision:reference-crashes; Keys
}
// ConfigError gains, ending Termination::Config, exit 1 (dispatch.md, Build, step 1):
//     #[error("keybindings.leader {} is not a key spec: {reason}", repr(.leader))]
//     Leader { leader: String, #[source] reason: KeySpecError },
// repr is termination.rs's Python repr; it quotes every spec and name, so no control character reaches a cell.
// The reference's "no keys in" error (KB/keyspec.py:149-150) has no variant: no spec past the Empty check reaches it.
```

## Interfaces

### Grammar

```text
# reference: KB/keyspec.py:33-66 (names, modifiers), 89-99 (the leader), 115-193 (the parse)
spec      = item , { item } ;
item      = group | char ;
char      = ? any character but "<" and ">" ? ;
group     = "<" , body , ">" ;                     (* body: every character up to the first ">" after "<" *)
body      = { modifier , "-" } , base ;            (* split on every "-": the last part is the base *)
modifier  = "C" | "A" | "M" | "S" ;                (* either case; M is A *)
base      = name | "leader" | ? one character ? ;  (* name and "leader" in any case *)
name      = "cr" | "return" | "enter" | "tab" | "space" | "bs" | "backspace" | "esc" | "escape" | "del" | "delete"
          | "up" | "down" | "left" | "right" | "home" | "end" | "pageup" | "pagedown" | "insert"
          | "f1" | "f2" | "f3" | "f4" | "f5" | "f6" | "f7" | "f8" | "f9" | "f10" | "f11" | "f12" ;
leader    = spec, in which a <leader> group is LeaderInLeader ;
```

A spec of one key binds that key; a spec of two keys or more is a sequence, matched by dispatch.md's chord engine.
`<leader>` contributes every key of the leader, so a leader of two keys makes `<leader>x` a sequence of three.

### Parse errors

Checked in this order; the first that applies is the error, and the spec binds nothing.

```text
# reference: KB/keyspec.py:94-98, 121-122, 127-147, 154-193
parse_leader  leader empty, or whitespace alone                             EmptyLeader
              then the leader's own parse, below, with <leader> refused      any error below; <leader> -> LeaderInLeader
parse         spec empty, or whitespace alone                                Empty
              then each item from the left:
  ">" outside a group                                                         UnexpectedClose
  "<" with no ">" after it                                                    Unclosed
  "<>"                                                                        EmptyGroup
  <leader>, any case, while parsing the leader                                LeaderInLeader
  a group's base, the part after the last "-":
    empty ("<C->", "<->", "<C-->")                                            MissingKey
    "leader" in any case, with modifiers ("<C-leader>")                       LeaderWithModifiers
    neither a name nor one character                                          UnknownKeyName { name: the base }
    one letter whose lowercase is more than one character                     Unlowerable { name: the base }
  then each modifier, from the left, not C, A, M, or S in either case         UnknownModifier { modifier }
a spec holding whitespace is not trimmed: " r" is the sequence Space, r
whitespace is Python's str.isspace: char::is_whitespace, and U+001C to U+001F, which Python counts and Rust does not
```

### Keys

How each written form becomes a `Key` before normalization. A modifier written twice counts once.

| Written                                      | `Key`                                                             |
| -------------------------------------------- | ----------------------------------------------------------------- |
| a character `c` outside a group              | `Char(c)`, case kept: `D` is `Char('D')`; a tab is `Tab`          |
| `<cr>`, `<return>`, `<enter>`                | `Enter`                                                           |
| `<tab>`                                      | `Tab`                                                             |
| `<space>`                                    | `Char(' ')`, as a space outside a group is                        |
| `<bs>`, `<backspace>`                        | `Backspace`                                                       |
| `<esc>`, `<escape>`                          | `Esc`                                                             |
| `<del>`, `<delete>`                          | `Delete`                                                          |
| `<up>`, `<down>`, `<left>`, `<right>`        | `Up`, `Down`, `Left`, `Right`                                     |
| `<home>`, `<end>`, `<pageup>`, `<pagedown>`  | `Home`, `End`, `PageUp`, `PageDown`                               |
| `<insert>`                                   | `Insert`                                                          |
| `<f1>` to `<f12>`                            | `F(1)` to `F(12)`                                                 |
| `<x>`, `x` one character                     | `Char(x)`, a letter lowered: `<D>` is `Char('d')`; a tab is `Tab` |
| `<C-…>`, `<A-…>`, `<M-…>`, `<S-…>`, combined | the base's key, `ctrl` for C, `alt` for A, M, `shift` for S       |
| `<S-…x>`, `x` a letter                       | `Char(x)` uppercased without shift, other modifiers kept          |
| `<leader>`                                   | the leader's keys, in order                                       |

```text
# reference: KB/keyspec.py:172-178 (shift on a letter alone is the uppercase letter; modifiers otherwise compose:
# <S-A-s> is the token alt+shift+s, which Textual decodes Alt+Shift+S as, Textual _xterm_parser.py:339-361,392-397;
# the binary's terminal delivers that key as Char('S') with alt, so <S-d> is Char('D') and <S-A-s> is Char('S') with
# alt, and S on a key other than a letter stays the shift modifier),
# KB/keyspec.py:185-192 (a base of one letter is lowered, so <C-S> is <C-s>), Textual keys.py:341-356
# (a character outside a group is that key, a tab character is tab, a space is space)
a letter is Python's str.isalpha: a char of general category Lu, Ll, Lt, Lm, or Lo, read with
unicode_general_category::get_general_category (char::is_alphabetic also takes Nl and marks, such as U+2160, which
the reference neither lowers nor uppercases); lowering and uppercasing use char::to_lowercase and char::to_uppercase
a group's letter base whose lowercase is more than one char (<İ>, <C-İ>) is KeySpecError::Unlowerable: an Invalid
report, and the action keeps its default key
# decision:reference-crashes: the reference passes the two-character lowercase to unicodedata.name, whose TypeError
# it does not catch, so it ends when the screen opens (KB/keyspec.py:190-192, Textual keys.py:341-356)
a letter whose uppercase is more than one char (<S-ß>) is kept as it is: Char('ß'), other modifiers kept
# decision:functional-parity, behaviour that exists only as an artifact of Python's str.upper: the reference binds
# the token "SS", which no key matches
```

### Matching

```text
# reference: KB/chord_engine.py:65-97 (tokens compare by equality), Textual 8.2.4 app.py:3935-3956
normalize   Tab with shift, and BackTab with or without shift, are BackTab without shift; every other key as is; it
            agrees with the binary's terminal, which reports Shift+Tab as BackTab without shift (runtime.md, The
            binary's terminal), so <S-tab> matches it as the reference's shift+tab token matches Textual's
match       a parsed key matches a fed key when normalize(parsed) == normalize(fed): code and all three modifiers
fed         the binary's terminal pushes the kitty protocol's disambiguate-escape-codes flag where the terminal
            supports it, as the reference's driver does (Textual drivers/linux_driver.py:277, "\x1b[>1u"):
            kitty-capable  Ctrl+I, Ctrl+M, Ctrl+[ and Ctrl+H arrive as Char('i'), Char('m'), Char('['), Char('h')
                           with ctrl, so <C-i>, <C-m>, <C-[> and <C-h> fire, as in the reference there
            legacy         Ctrl+I, Ctrl+M, Ctrl+[ arrive as Tab, Enter, Esc, so <C-i>, <C-m>, <C-[> never fire, as in
                           the reference there
never fed   on either: a Char with shift (runtime.md, The binary's terminal, next_event: the fold), so <S-1> and any S
            on a key that is not a letter or a named key; a control character other than tab
differences what Textual decodes and the binary's terminal does not, under decision:functional-parity, behaviour that
            exists only as an artifact of Python or its libraries:
            Ctrl+H, legacy     Textual: backspace, so <bs> fires and <C-h> never; binary: Char('h') with ctrl, so
                               <C-h> fires and <bs> does not (Textual _ansi_sequences.py:31)
            Ctrl+Space         Textual: ctrl+@, which <C-space> never matches; binary: Char(' ') with ctrl, which it
                               does (Textual _ansi_sequences.py:23)
            Ctrl+Alt+letter    Textual: ctrl+<letter> on legacy, alt+ctrl+<letter> on kitty, so <C-A-x> never fires
                               and on legacy Ctrl+Alt+X fires <C-x>; binary: Char(x) with ctrl and alt, so <C-A-x>
                               fires and <C-x> does not
```

### Config values

`spec_text` renders a `[keybindings.bindings]` value as the spec the reference parses, its `str()` of the value.

```text
# reference: config/workspace.py:371
String      the string's value: the value of v in toml::from_str of "v = <text>"
Integer     the text: TOML's decimal rendering, so 0x10 is "16"
Float       float_repr (termination.rs) of the value, Python's repr
Boolean     "True" or "False"
Datetime, Array, Table
            the text as ConfigValue holds it
            # decision:functional-parity: the reference parses Python's str() of a datetime, list, or dict
```

### Key text

```text
# reference: Textual 8.2.4 app.py:1982-2010 (App.get_key_display), keys.py:257-308 (KEY_DISPLAY_ALIASES and
# format_key), as the reference's footer draws them; runtime.md, Key dispatch, footer
Char(' ') space         Enter     ⏎               Tab     tab      BackTab  shift+tab    Esc     esc
Backspace ⌫             Delete    del             Insert  insert   F(n)     f<n>
Up        ↑             Down      ↓               Left    ←        Right    →
Home      home          End       end             PageUp  pgup     PageDown pgdn
Char(c)   c itself, a printable char as typed (a backslash is \, a comma is ,); a control char, a line feed
          included, its caret or \u{..} name: each C0 control and DEL its caret form (LF -> ^J, ESC -> ^[,
          DEL -> ^?), each C1 control its \u{..} form (U+009B -> \u{9b}), so no control reaches a cell
modifiers   "alt+" then "shift+" before the key, and "^" directly before it for ctrl: Ctrl+K is ^k, Ctrl+Alt+S is
            alt+^s, Shift+Up is shift+↑, Ctrl+Space is ^space
a sequence  each key's text, joined by one space: \ S
```
