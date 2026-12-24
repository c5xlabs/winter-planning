# Command-line style decisions

## A bare command (decision:cli-style/bare-command)

**Decider:** product owner

**Open.** Whether `winter workspace` and its groups, run with no command, print their help on stdout and exit 0, as
`winter`, `winter hub`, and `winter runner` do, and whether an unknown guide exits 2 there as it does in those two.
Today the first goes to stderr with exit 2 and the second exits 1, so a script that tests for either would notice. It
blocks the last part of `product:existing-calls-keep-working`. Winter Workspace 0.1.0 ships with today's behavior, so
the earliest release that could carry the change is 0.2.0. Recommended: change `winter workspace` there, since three of
the four already agree. Until this is decided, `workspace-bare-exit` is not filed.

## Sharing the style (decision:cli-style/shared-check)

**Decider:** engineering

The CLIs share the written style and one check, not code. The launcher and Workspace use clap, and Fleet reads a table;
what they could share is about a hundred lines of layout, while a shared crate would tie three repositories' releases
together and force one of two parsers on all of them. The check reads only what an executable prints, so it holds
whatever is behind it. It lives in `c5xlabs/winter`, because a product may depend on the platform but never on the
governance repository.

## Fleet's own renderer (decision:cli-style/fleet-renderer)

**Decider:** engineering

`winter hub` and `winter runner` keep their command table and renderer instead of moving to clap. Clap has no grouped
command lists, so Workspace already draws its own, and Fleet's table is also what its API bindings, documentation
guards, and guide examples are checked against. Moving would rewrite the parsing of over 260 commands to change how
their help looks. Reconsider it if shell completion is wanted, which clap can generate.

## Help is outside client parity (decision:cli-style/help-outside-parity)

**Decider:** engineering

The comparison with the Python clients covers requests, results, streams, and exit codes, not help or the wording of
usage errors. Its tests hold both byte for byte today, which would freeze Click's layout until those clients are
removed. Fleet can therefore change its help before `epic:fleet/feature-removal/python-clients` lands.

## Where the older commands are explained (decision:cli-style/legacy-guide)

**Decider:** product owner

The launcher's help doesn't mention the Python commands at all. `winter context legacy` lists them and says how to turn
them on, and the refusal a person meets already says the second.
