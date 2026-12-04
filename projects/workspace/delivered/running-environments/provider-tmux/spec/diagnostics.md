# Diagnostics

The tmux provider's checks for `winter doctor`: prerequisites, declarations, the shared server, and sessions this
workspace left under another name. They replace the reference's `workflow/doctor.sh` and its `service_manifest validate`
helper, which ran Python (`decision:rust-replacement`). Sessions, `Ownership`, and the server environment are
[sessions-and-launch.md](./sessions-and-launch.md); declarations and violations are
[service-declarations.md](./service-declarations.md). Reference locations are paths under `src/` of the
`winter-service-tmux` repository at `30b8ce1`; `hooks/` and `workflow/` paths are from its root. Message wording is the
binary's own (`decision:functional-parity`).

## Domain

```rust
// crates/core/src/services/tmux/doctor.rs — product:tmux-terminal-services, product:tmux-owned-recovery
// The tmux implementation of ServiceProvider::doctor; DoctorCheck and CheckStatus are provider-contract.md's, and
// how `winter doctor` collects them is its Doctor section. Every check below, in order. Reads only: no tmux call that
// starts a server, changes a session, or signals; no value lookup; no file written.
fn doctor(&self, call: &mut Invocation<'_, '_>) -> Vec<DoctorCheck>;
```

provider-contract.md is
[../../service-orchestration/spec/provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain and Doctor.

## Interfaces

### Checks

```text
# reference: workflow/doctor.sh; service_orchestrator/modules/orchestrate/tmux_server.py:69-82
 1  "tmux binary"
      tmux found and `tmux -V` exits 0         -> pass, message: its output
      otherwise                                -> fail "tmux not found on PATH"; remediation: install tmux with the
                                                  system's package manager
 2  "config.toml manifest"
      load fails                               -> warn "skipped: configuration failed"; the dispatch's
                                                  "configuration" check fails with the DeclarationError
                                                  (provider-contract.md, Doctor)
      the static env-file parse fails (NotUtf8 or a read error)
                                               -> fail naming the env file and the error
      validate(decls, env_file(call.files, root, decls)) is empty
                                               -> pass
      otherwise                                -> fail "<n> violation(s): <each, joined by "; ">"; remediation: fix
                                                  <root>/.winter/config/service-tmux/config.toml
    the prefix for checks 3, 4, and 9 is the loaded session_prefix, else Invocation.service_prefix
 3  "session-name collision"
      tmux absent, or check 2 failed, or no prefix
                                               -> warn "skipped: <why>"
      no winter server                         -> pass
      rows named "<prefix>-…" that are Foreign or Unmarked for their scope
                                               -> warn listing each, Foreign with its owner, Unmarked as "ownership
                                                  unproven"; remediation: set another service_prefix, or stop the
                                                  sessions once confirmed with `tmux -L winter kill-session -t '=<name>:'`
      none                                     -> pass
    registered deviation, decision:running-environments/provider-tmux/recovery-identity: the reference judged a session its own
    when its suffix was `workspace` or named a directory of the root with a child directory holding a `.git` file (doctor.sh:183-191), never
    by a mark
 4  "default-server sessions"                 only when tmux is present, check 2 passed, and a prefix is known
      `tmux -L default list-sessions` rows named "<prefix>-<suffix>" where <suffix> is `workspace` or a directory of
      the root with a child directory holding a `.git` file
                                               -> warn listing them: no action reaches the default server;
                                                  remediation `tmux -L default kill-session -t '=<name>:'`, then up
      none, or no default server               -> pass
 5  "winter server environment"
      tmux absent                              -> warn "skipped"
      `show-environment -g` fails (no server)  -> pass
      leaked names: each NAME=VALUE line whose NAME is not of the Server environment's list, not LC_*, not PWD,
      and not PATH equal to the baseline; sorted
                                               -> warn naming their count and the first 8; remediation: expected when
                                                  ~/.tmux.conf sets them, else stop every scope on the server,
                                                  confirm `tmux -L winter ls` is empty, then up
      none                                     -> pass
 6  "config.toml layout_hook"                 only when the committed config.toml, read with call.files, has a non-empty string
                                               layout_hook (the overlay is not read, as the reference's grep does not)
      <dir>/<layout_hook> call.host.is_executable (access X_OK)
                                               -> pass
      call.host.is_file, not executable        -> warn; remediation chmod +x <path>
      absent                                   -> warn; remediation: create it or remove the key
 7  "pane login shell"
      the snapshot's SHELL, else /bin/sh, run as `<shell> -l -c 'command -v winter'` with the Server environment,
      cwd the root, stdin null, a 10 s timeout
      exit 0                                   -> pass, message: the path printed
      otherwise                                -> fail: panes cannot run `winter env <scope> --resolve`, so services
                                                  start without their scope; remediation: put the directory holding
                                                  winter on PATH in the login profile. Winter does not supply it.
 8  "process inspection"
      `pgrep -P <the binary's pid>` exits 0 or 1, and `ps -o etimes= -p <the binary's pid>` exits 0 with a decimal
                                               -> pass, message: call.host.os()
      call.host.os() is not "linux"             -> fail: recovery is supported on Linux only; down and restart
                                                  refuse to signal here; remediation: stop the panes' processes
                                                  by hand, then `tmux -L winter kill-session -t '=<name>:'`
      otherwise                                -> fail naming the program, its exit, and the operating system:
                                                  down and restart cannot verify a stop and uptime probes read
                                                  unhealthy here (stop-and-recovery.md, Process table)
 9  "renamed sessions"
      winter-server rows whose @winter-workspace is this root and whose name is not "<prefix>-<@winter-scope>"
                                               -> warn listing each with its scope: left from an earlier prefix, no
                                                  action reaches it; remediation
                                                  `tmux -L winter kill-session -t '=<name>:'` once confirmed
      none, or no server                       -> pass
```

Checks 7, 8, and 9 are new: the reference's doctor diagnosed no login-shell prerequisite, no process-inspection support,
and no session left under a changed prefix. Checks 8 and 9 are registered deviations under
`decision:running-environments/provider-tmux/recovery-identity`; check 7 is a registered deviation,
decision:running-environments/provider-tmux/reference-corrections (`product:tmux-terminal-services`).
