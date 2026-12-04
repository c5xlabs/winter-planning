---
name: probe-runners
external: github:paul-gross/winter#615
depends-on:
  - probe-protocol
  - script-preflight
  - script-invocation
  - epic:agent-ready-operation/extension-declarations
---

# Run the workspace's and each extension's doctor probe

Adds `run_workspace_probe` and `run_extension_probes` of [invocation-contract.md](../spec/invocation-contract.md), Check
results. They start the two doctor probe rows of Seams, captured, and turn every outcome into `ProbeResult`s. That
includes the preflight refusals, the start failure, and the manifest failure, as the probe column of Script preflight
and Check results give them. Delivers the probe runners of the check-outcome bullet of `product:controlled-execution`
and its continuation bullet for probes: one extension's failure never hides another's results. Under
`decision:agent-ready-operation/execution-policy` the probes run with no deadline and no output limit. The membership
and adoption are those of
[extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md), and the
manifest failure is that of
[extension-manifest.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-manifest.md),
Failure handling. Nothing calls the runners until `epic:agent-ready-operation/workspace-diagnostics` adds
`winter doctor`.

## Change

- `run_workspace_probe` reads the workspace `doctor` key. When it is absent or `""`, there is no result. Otherwise the
  key is preflighted against the root, and the probe runs with the workspace probe row's call through the program port's
  `run`. Its output is decoded with invalid bytes replaced and parsed with source `project`.
- `run_extension_probes` walks `set.extensions` in order. It takes only members with a manifest file for which
  `adopts(mode, e, Doctor)` holds, so nothing runs under `adopt_extensions = "none"`. A failed manifest load is one
  `fail` result named `manifest`, with source the extension's name and message the `ManifestError`'s text. A manifest
  without `doctor` adds nothing. Otherwise the script is preflighted against the extension's source and run with the
  extension probe row's call. Results take the extension's resolved prefix as source.
- A preflight refusal is one `fail` named `doctor`, and the script does not run. A script that is not executable gets a
  remediation naming the path and how to make it executable. A start error is one `fail` whose message says that the
  program could not be started and gives the error's text.
- `lib.rs` re-exports `CheckStatus`, `ProbeResult`, `run_workspace_probe`, and `run_extension_probes` by name, for the
  component tests, as `context/architecture/changes.md`, A domain module, has it for an entry no command reaches yet.

## Acceptance

- Component tests with real scripts: a workspace probe printing two records and exiting 0 gives two results with source
  `project`, in order. The script observes cwd at the root and `WINTER_WORKSPACE_DIR`, and no `WINTER_EXT_DIR`.
- A component test: a workspace `doctor = ""` and an absent key each give no result.
- Component tests: an extension probe gives results with source the resolved prefix. It observes the base five, with
  `WINTER_EXT_DIR` the extension's source. A second extension's probe still runs after the first one exits 1 with stderr
  `down`, whose final result is `fail` named `doctor` with message `down`.
- Component tests: a manifest with `[provision]` gives one `fail` named `manifest`, with source the extension's name,
  and the next extension still runs. Under `adopt_extensions = "none"` no extension probe runs, but the workspace probe
  still does.
- Component tests: an escaping path, a missing file, and a file that is not executable each give one `fail` named
  `doctor` with the prefix as source, and nothing starts. Only the third carries a remediation, which names the path.
- A component test with a fake program port whose `run` fails to start gives one `fail` whose message holds the error's
  text.
- A component test: a probe that writes 2 MiB of records to stdout has every record read, so no output limit applies.
- `cargo dev gate slice` exits 0.

## Out of scope

- `winter doctor`, its other probes, the order it prints in, and its exit code:
  `epic:agent-ready-operation/workspace-diagnostics`.
