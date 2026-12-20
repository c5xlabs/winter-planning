# Winter Fleet identity specification

For `epic:winter-rebrand/product-identity`.

## System

`product:fleet-identity`, `engineering:display-boundary`: the application supplies the role. Shared shell components
render the product and role separately from the current tenant, project, runner and page.

| Surface                                    | Owned presentation                                                                                                                                                                                 |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `web/projects/{hub,runner}/src/index.html` | Document title and accessible loading content inside `app-root` identify Winter Fleet and the role before JavaScript starts. Keep the base URL and favicon address.                                |
| Hub                                        | Boot sidebar and app bar in `shell/app.html`, login and invite headings, side-nav brand, inaccessible and failed-load states identify the hub.                                                     |
| Runner                                     | Local panel heading, connecting, disconnected and error states identify the runner host even without a selected runner.                                                                            |
| `web/projects/fleet/src/lib/shell`         | `board-header` and `mobile-appbar` use the same product mark and role label as the desktop navigation. Compact marks retain the accessible name.                                                   |
| Distribution                               | Both Angular outputs and the [wheel's embedded apps](../../../work/winter-rebrand/python-package/spec.md#flows) carry the same title, icon and shell name. A placeholder index is not a built app. |

## Domain

```text
owned copy    = product, role, state, action label, authored explanation
bound value   = hub address, tenant, project, runner, chunk id, user text, stored command, artifact, transcript
machine key   = route, query, fragment, test id, storage key, wire field, problem type, model alias

fixture       = hub "https://blizzard.example.invalid", project "Blizzard", transcript "blizzard runner",
                old artifact name and bytes
before boot   → document title and accessible loading name contain Winter Fleet + role
after boot    → shell name contains Winter Fleet + role; project still reads "Blizzard"
deep link     → same route parameters, selected scope, work id, transcript and artifact bytes
```

`engineering:identity-boundary`: change literals at their source. Never substitute over rendered HTML, serialized
responses, generated API types or saved content. Keep `urn:blizzard:problem:*` and `blizzard:frontier` literal.

## Interfaces

`product:actionable-guidance`: a suggested action carries the operation, target scope, execution location and applicable
installation. The renderer quotes each argument for the shown shell and excludes credentials.

| Source                  | Rendering rule                                                                                                                                                                                 |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Hub board error or help | `winter hub chunk get <chunk-id> --tenant <tenant-id> --hub-url <hub>` with `<hub>` from `GET /api/me`'s `public_url` and the selected tenant's id.                                            |
| Setup                   | `setup/config-cli.model.ts` and urgency hints use the registered hub command with the original record slug. Preserve required operands and scope.                                              |
| Runner recovery         | Compose new takeover hints at `runner/lifecycle/takeover.py` with the host, directory and runner selection intact. Display peer-supplied commands verbatim with their origin.                  |
| Missing daemon          | `projects/runner-cli/src/operator.rs` points to the owning host's [service operation](../../../work/winter-rebrand/service-runtime/spec.md#system). `winter runner start` clears a pause only. |
| Help and guides         | Link the installed role's `context [TOPIC]`. The migration index maps Blizzard → Winter Fleet, `blizzard hub` and `blizzard runner` → their live roles or versioned host operations.           |

```python
# src/blizzard/wire/me.py, served by GET /api/me (src/blizzard/hub/api/me.py)
class MeResponse(WireModel):
    ...
    public_url: str | None = None  # additive; HubConfig.public_url, null when unset
```

Every hub command the board renders, Setup included, carries `--tenant` and `--hub-url`; runner-host commands carry
their host selection instead. If `public_url` or the tenant is unknown, show the command as non-copyable text with a
`<hub>` or `<tenant-id>` placeholder and name the `public_url` setting or the tenant selection that fills it. Show only
the service spellings the named release ships, so `winter-hubd` and `winter-runnerd` under
`decision:winter-rebrand/service-names` appear only from the release that adds them.

## Flows

```text
engineering:example-accuracy
authored docs + CLI help/diagnostics + rendered board hints + embedded topics
  → classify by source location: current | migration(release) | historical | machine value
  → expand current and migration examples with inert fixture ids, paths and URLs
  → parse argv without running the command
      live     → that release's projects/<role>-cli/commands.json and alias grammar
      context  → that role's embedded catalog lookup (epic:cli-context)
      service  → that release's local Click command tree and required host
  → reject unknown role, command, option, missing operand, wrong scope, unresolved topic or version
```

Use the syntax-only example path from `epic:cli-context`. Include generated hints from both packaged apps; report the
source and offending grammar element. A quoted historical example cannot serve as a current action.
