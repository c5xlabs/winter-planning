# Differential case protocol

## Data

```text
Inventory row = (role, registered path, owner, grammar, hidden, aliases, implementation, branches, case IDs)
Implementation = (implemented or pending, enabled alias spellings)
Branch        = (condition, authority, ordered calls with repeat/optional conditions, output modes, effects)
Call          = (operation key, path values, ordered query pairs, application headers, media, body)
Case          = (id, row, spelling, argv tail, stdin bytes, terminal, cwd tree, environment, initial state,
                 scripted peers, clock/zone, expected observations, allowed differences)
Observation   = (argv, requests in order, stdout bytes, stderr bytes, exit or signal, changes, external effects)
Difference    = (case, field, reference value or pattern, required candidate value or pattern, authority)
```

`engineering:command-evidence`. Inventory keys are registered paths, including hidden deprecated leaves. Record `show`
and `read` under `get`. Record exclusions separately. A branch can have zero calls, including the `hub settings unset`
refusal. Keep the inventories and cases in Blizzard; no production dependency on planning, the reference executable, or
the comparison harness.

### Coverage joins

```text
live registration = walk(reference role, group.list_commands(context) → group.get_command(context, name))
planned paths     = included registrations, each assigned to one command spec
included          = live leaves − explicit exclusions
alias group       = included get whose parent resolves show and read to that same command
candidate paths   = planned paths marked implemented
candidate aliases = enabled spellings in the alias groups
binding           = (role, method, OpenAPI path template) → unique operationId
```

Compare declared parameters in order, including secondary names, hidden flags, kind, requiredness and type. Also capture
arity, repeatability, choices, ranges, defaults, environment sources and callbacks affecting parsing. Exclude
interpreter addresses and dependency-injection objects. Check actual help and parser behavior separately. The CLI
snapshot cannot attest to all those properties. No group, option, route, repeated call or alias adds a leaf.

Expand optional project routes both ways. Resolve analytics datasets to concrete paths, including NDJSON. Include
preflights, lookups, conditional reads, pagination, polling and cleanup in the branch that performs them. Classify
browser navigation, callback, child launch and trace POST separately from generated service calls. Every service call
must match its branch and generated operation. Do not require every daemon operation to have a CLI caller.

Compare [runner selection](commands.md#runner-selection) with the same host listings across branches:

- Halted, unserved record with ID: `token set` and `retire` each send one host write; `status` stops after discovery. A
  served runner paused by the Hub still receives the status request.
- Missing ID: compare the token refusal with retirement's no-match diagnostic. Neither sends a write.
- Ambiguous name across served and unserved records with IDs: all three stop after discovery. Repeat with one ID-less
  namesake instead of the unserved record: only retirement selects the identified record.
- `tick --host`: assert the health probe and host tick without runner discovery.

## Flows

```text
case → create two equivalent fresh worlds → blizzard ROLE <tail>  |  winter ROLE <tail>
     → record each process and peer independently → assert expected effects → compare → destroy worlds
```

Keep scripted peer comparisons in `tests/fleet-cli`. For acceptance against running daemons, `full` selects the
applicable Playwright Test specs under `tests/service/hub/` and `tests/service/runner/` (`service-hub` and
`service-runner`). Use the harness's tenant clients and runner-host fixtures, with a mock Hub for Runner alone. Run all
full-stack pairings in `tests/service/fleet/` (`service-fleet`), enrolling a real Runner in the test's own tenant on the
shared real Hub. Bind external seams to `blizzard-mock` and scope controls to the test's own resources.

Provide temporary HOME, XDG roots, workspace, sessions and cache; clear inherited credentials, proxies, telemetry and
service selectors. Use synthetic identities, loopback or private Unix sockets, local trace sinks and controlled browser
and child substitutes. Deny external egress. Give each run fresh peer state. Never run a reference daemon entry point,
bare role or stopped-host fallback for comparison. Test those Rust boundaries with explicit expectations. For mixed
commands allow only a running fixture on the reference side; simulate probe failure on Rust alone.

Compare methods, encoded targets, query multiplicity, selected peer, application header presence and values, media and
body. Compare JSON structurally with types, array order, absence and null distinct; compare opaque bytes exactly. Ignore
transport-generated framing headers. Assert call counts and order even on failure, including no extra requests after a
lost reply. Compare stream bytes independently without trimming, exit status, files and modes, trace events, child
invocations and observable service state. Keep secrets synthetic and redact them from reports.

Bind nondeterministic values such as ports, timestamps, IDs and trace IDs per field after validating their formats and
relationships across observations. Translate executable prefixes only at specified command-name positions. Never rewrite
user content, saved assignments or raw service payloads. Report the first mismatch with case, branch and field. Fail
unused exceptions as well as unexpected differences.

Binding decisions and explicit scope limits take precedence over reference behavior. Keep documented older inputs and
refusal shapes as independent expected cases, including when the current reference no longer exercises them. For
`decision:fleet-cli-parity/refusal-identity`, pair recognized types with conflicting legacy codes, unknown types with
known codes, and absent types with and without codes. Check untyped, uncoded Hub 401/403 and hostless runner-add 404/405
against the generic refusal contract. Record each removed Python hint as a case-specific difference.

For `runner artifact get`, no Runner problem type or legacy code identifies a missing published artifact. Assert the
original refusal, exit 1 and no staged request or hint. Cover the text-detail 404 with and without a matching staged
name, omitted and explicit node scope, other scopes, epoch zero, unknown types and unrelated refusals including the
Hub's `urn:blizzard:problem:system-artifact-not-found`. Record request and diagnostic differences from Python per case.

Release-specific removal allowances do not authorize other removals. For `decision:reference-crashes`, assert the
specified omission or failure and safe diagnostic in place of the traceback. Record the exception at that case. An
unresolved conflict or new departure needs a decision before it can enter the allowed differences.
