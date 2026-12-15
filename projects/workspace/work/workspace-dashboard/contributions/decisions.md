# Dashboard contributions decisions

## Replace imported Python contributions (decision:workspace-dashboard/contributions/contribution-replacement)

The in-process Python plugin seam is not reproduced: Workspace embeds no Python, imports no plugin, and hosts no
compatibility layer, under `decision:rust-replacement`. Dashboard plugins exchange data with external programs in any
language; `decision:workspace-dashboard/contribution-scope` covers the parity build alone.
