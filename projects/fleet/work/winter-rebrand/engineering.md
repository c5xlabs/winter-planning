# Winter Fleet migration constraints

For `initiative:winter-rebrand`.

## Release boundaries (engineering:additive-transition)

Keep supported surfaces through their deprecation window under `decision:winter-rebrand/compatibility` and
`engineering:release-versions`. The migration can finish with no active dependence on an old name while its removal
awaits a separately authorized breaking release; only the Python clients and the trace names break inside the migration,
under `decision:winter-rebrand/compatibility`.

Acceptance:

- Compare each changed command, configuration key, durable path and published contract against supported releases.
  Include a change note with each affected change under `decision:release-policy-baseline`. Record replacements and
  upgrade instructions before retiring a spelling.
- A transitional implementation has one behavior behind both spellings and names the condition for removal. No
  general-purpose alias registry, second store or permanent dual-write path is required.

## Names that carry identity (engineering:identity-boundary)

Classify names by what reads them. Preserve machine contracts and stored identities across the rename unless an explicit
migration maps both ends of the change.

Acceptance:

- Existing API clients and event readers can read the same logical output; trace consumers get the same spans under the
  names of `decision:winter-rebrand/trace-break`. No bulk substitution in stored work, signed data, released artifacts,
  migration revisions or customer-authored content.
- Upgrade diagnostics and inventories contain identifiers and paths, never credential values or secret material.
