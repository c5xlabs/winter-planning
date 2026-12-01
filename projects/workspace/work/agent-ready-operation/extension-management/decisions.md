# Extension management decisions

## Generated context retention (decision:agent-ready-operation/extension-management/context-file-retention)

**Decider:** product owner

A run that renders no row for `AGENTS.winter.md` leaves the file as it was; it is removed by hand. The reference tool
deletes it and reports `agents_winter_removed` whenever any declared repository is left but none renders a row, such as
an `extension = false` entry or a standalone without a manifest under `winter`; this is a registered deviation. With
`adopt_extensions = "none"`, or with no repository left, the file is kept, as in the reference tool.
