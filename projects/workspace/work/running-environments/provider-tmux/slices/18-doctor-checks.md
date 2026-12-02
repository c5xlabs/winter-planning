---
name: doctor-checks
external: github:paul-gross/winter#464
depends-on:
  - declaration-violations
  - tmux-client
  - process-table
---

# The tmux checks of `winter doctor`

Adds `services/tmux/doctor.rs` of [diagnostics.md](../spec/diagnostics.md): the nine checks, in order, replacing the
reference's `doctor.sh` and its Python validator under `decision:rust-replacement`. Delivers the prerequisite-diagnosis
bullet of `product:tmux-terminal-services` and the diagnosis bullet of `product:tmux-owned-recovery`. Checks 8 and 9 are
registered deviations under `decision:running-environments/provider-tmux/recovery-identity`, and check 7 one under
`decision:running-environments/provider-tmux/reference-corrections`. `DoctorCheck` and `CheckStatus` are
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md)'s.

## Change

- `services/tmux/doctor.rs` holds the checks, and `Tmux::doctor` answers them.
- Checks 1 to 9 with the names, statuses, messages, and remediations of the Checks block: tmux binary; the declarations
  and their violations; session-name collisions; default-server sessions; leaked server environment names; the committed
  `layout_hook`; the pane login shell finding `winter`; process inspection; sessions left under another prefix.
- The prefix for checks 3, 4, and 9 is the loaded `session_prefix`, else `Invocation.service_prefix`.
- Check 7 runs `<shell> -l -c 'command -v winter'` with the Server environment, cwd the root, stdin null, and a 10 s
  timeout; its failure says Winter does not supply the prerequisite.
- Reads only: no call that starts a server, changes a session, or signals; no lookup; no file written.

## Acceptance

- A unit test per outcome row of each check, through `Tmux::doctor`, over a recording `RunPrograms` and an in-memory
  host.
- Unit tests: a load failure makes check 2 warn "skipped: configuration failed" and check 3 warn skipped; two violations
  are joined by `"; "`; an env file that is not UTF-8 fails check 2 naming it.
- A unit test: check 5 sorts leaked names and lists the first 8, ignoring `LC_*`, `PWD`, and the baseline `PATH`.
- A unit test: check 8 with the in-memory host's `os()` set to `macos`, read as `ProviderHost::os()`, fails with the
  manual-stop guidance.
- A unit test over a full run: the recorded calls are only `-V`, `list-sessions` on both servers, `show-environment -g`,
  the login shell, `pgrep`, and `ps`; nothing is written or signalled.
- `cargo dev gate slice` exits 0.

## Out of scope

- The `winter doctor` command and where provider checks sit in it: `epic:agent-ready-operation/workspace-diagnostics`
  and `epic:running-environments/service-orchestration`.
