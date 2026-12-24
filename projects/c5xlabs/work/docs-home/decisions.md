# Winter's site decisions

## How the site opens (decision:docs-home/opening)

**Decider:** engineering

Everything Winter's site needs lands and is previewed first, and a repository variable, `WINTER_SITE`, keeps it from
being published until the owner sets it. The documentation then opens at the moment its old pages can start forwarding,
as `decision:c5xlabs/documentation-switch` requires, and not whenever the last change happens to merge. The variable is
removed once the site is open.
