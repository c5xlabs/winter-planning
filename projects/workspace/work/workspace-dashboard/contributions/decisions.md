# Dashboard contributions decisions

## Replace imported Python contributions (decision:workspace-dashboard/contributions/contribution-replacement)

The in-process Python plugin seam is not reproduced: Workspace embeds no Python, imports no plugin, and hosts no
compatibility layer, under `decision:rust-replacement`. Contributions return as data from external programs through this
epic's contract, which lies outside the parity build; until it lands, `decision:workspace-dashboard/contribution-scope`
states what the binary does with existing plugins.
