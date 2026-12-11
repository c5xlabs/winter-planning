---
name: provision-check
external: github:paul-gross/winter#711
depends-on:
  - doctor-run
  - epic:running-environments/resource-provisioning
---

# Provision check: every fault of the workspace's `[provision]` table

Adds `doctor::provision::Lenient`, `lenient`, and `provision`, and calls `provision` as step 7 of `run`, after the
provider results. Builds [core-checks.md](../spec/core-checks.md), Provision. Delivers the provision bullet of
`product:workspace-health-inventory` and the provision judgement of `engineering:health-shared-judgement`: every fault
is reported, where `provision::parse_handlers` stops at the first. The fault texts are
`termination::ProvisionEntryError` and the keys are those of
[provision-declarations.md](../../../../delivered/running-environments/resource-provisioning/spec/provision-declarations.md).
An array or table `scope` is a registered deviation of `decision:reference-crashes`; reading no extension manifest is
one of `decision:workspace-provision-handlers`.

## Change

- `lenient` is pure. It walks the raw `[provision]` table in document order as Provision gives it and collects every
  fault as a `ProvisionEntryError`: an unknown sub-target, a value that is not an array, an element that is not a table,
  then per entry its unknown keys, its scope, `apply` and each present `destroy`, `reset`, and `clean`,
  `required_services` under `dependency`, `project`, and `name`. No fault stops the entry. `RequiredServicesType` is
  never produced, and `entries` counts every element of every sub-target array.
- A `name` is recorded as seen in its scope whatever other faults its entry has, so a later entry of any sub-target with
  that name and scope gives `NameDuplicate`.
- `provision` answers no row for an empty table, one `fail` named `provision manifest: project` per fault, in order,
  with the fault's text as message, and otherwise one `pass` with `<entries> provision handler(s) valid`. No row has a
  remediation.
- `projects` are the explicit names of `config.project_repositories`, as `parse_handlers` reads them.
- No extension's `winter-ext.toml` is read, and no `provision manifest: <prefix>` row is written.

## Acceptance

- Unit tests of `lenient` (`workspace:unit-test`), one per fault row of Provision, each giving its
  `ProvisionEntryError`.
- A unit test: an entry with an unknown key, no `scope`, and an `apply` of `[1]` gives `UnknownKeys`, `MissingScope`,
  and one `apply` fault `ItemNotString`, in that order, where `parse_handlers` over the same table refuses with one
  fault alone.
- A unit test: `scope = ["workspace"]` gives `InvalidScope` with the array as its value, and the entry's other rows
  still run.
- A unit test: two entries named `db` with scope `workspace`, one under `dependency` and one under `resource`, give one
  `NameDuplicate` on the second, also when the first has another fault.
- A unit test: `required_services` under `dependency` gives `RequiredServicesNotAllowed` whatever its type, and under
  `resource` a value of the wrong type gives no fault.
- A unit test: `project` under scope `workspace` gives `ProjectNotAllowed`, and a name no project declares explicitly
  gives `ProjectUnknown` with the declared names sorted.
- Unit tests of `provision`: an empty table gives no row; `{dependency = []}` gives `pass`
  `0 provision handler(s) valid`; two valid entries give `pass` `2 provision handler(s) valid`; three faults give three
  `fail` rows in order with the faults' texts and no remediation.
- A unit test of `run`: a `[provision]` with faults gives its `fail` rows after the `services` row, and the run goes on;
  with an extension manifest declaring `[provision]`, every `provision` row is named `provision manifest: project`.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).
