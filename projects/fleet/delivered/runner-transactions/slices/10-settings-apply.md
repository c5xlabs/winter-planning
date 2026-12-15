---
name: settings-apply
depends-on:
  - settings-records
code:
  - blizzard/src/blizzard/runner/store/internal/host_settings_apply_store.py::HostSettingsApplyStore
  - blizzard/src/blizzard/runner/store/internal/apply_handle.py::ApplyHandle
  - blizzard/src/blizzard/runner/settings/authoring.py::HostSettingsApplication
external: github:paul-gross/blizzard#2749
---

# Settings apply

Opens the settings apply and export in the domain, removing the apply handle and its adapter. Delivers
`engineering:one-write-entry`, `engineering:database-scoped-units`, and `engineering:read-units` for the settings
family. Spec [handles.md](../spec/handles.md#the-settings-apply-in-target-form) and
[adapters.md](../spec/adapters.md#handle-composed-writes).

## Change

- `HostSettingsApplication.apply` opens the host opener's `begin()`, declares the host settings, both host record kinds,
  and each stated runner in one `lock_set`, reads the held state on the unit, and writes through the plain methods; a
  dry run raises to roll the unit back.
- `export` opens `IRunnerReadUnits.read()` and takes the same reads.
- `HostSettingsApplyStore`, `IApplyHostSettings`, `IApplyHandle`, `ApplyHandle`, `apply_of`, `HostSettingsRecord.lock`,
  `_lock_identity`, and every apply `*_locked` method (`lock_locked`, `snapshot_locked`, `records_locked`,
  `write_locked`, `apply_locked`) are removed.

## Acceptance

- One apply carrying a host settings write and two runners' settings writes commits or rolls back whole
  (`blizzard:component-test`).
- The export reads the host and every runner record through one read unit (`blizzard:component-test`).
- The apply's refused document and dry run pass unchanged (`blizzard:component-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`).
