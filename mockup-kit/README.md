# Fleet mockup kit

What Fleet mockups are built on, so a proposed screen looks like the application it would join.

- `kit.css` holds the design tokens, the hub and runner shells, and the components.
- `brand-mark.svg` is the Blizzard snowflake.

## Source

The design system is the web workspace of `paul-gross/blizzard`, read at commit `8e647fd`. The `:root` block is copied
from `web/projects/fleet/src/lib/core/design/tokens.css` with its comments removed. Component classes are named after
the components in `web/projects/fleet/src/lib/kit/`, without their `kit-` prefix, and the shells follow
`web/projects/hub/src/app/shell/` and `web/projects/runner/src/app/shell/`.

## Reference shell

Copy the shell for a new screen from one of these:

- Hub: `projects/fleet/work/sentinel-agents/mockups/hub.html`
- Runner: `projects/fleet/work/sentinel-agents/mockups/runner.html`

## What isn't faithful

- Menus, dialogs, tooltips, focus rings, and loading and empty states are not reproduced.
- Form controls are the browser's own, lightly styled.
- Badges and chunk cards are simplified, and the boards' lanes are illustrative.
- The phone layout only stacks the desktop one. The real apps have their own title bar and bottom tabs.
- The tenant and project switchers and the header's menu are drawn but do nothing.
- The classes under "Sentinel pieces" are proposals, with no shipping component behind them.
