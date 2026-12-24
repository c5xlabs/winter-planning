---
name: remove-switch
external: github:c5xlabs/sites#24
depends-on:
  - forward-old-docs
---

# Take out what only the opening needed

Repository: `c5xlabs/sites`. Winter's site is open, so the variable that kept it closed and the script that made the
forwarding pages have no more use. Closes the strategy of `decision:docs-home/opening`.

## Change

- The publish workflow publishes both sites on every merge, and no longer reads `WINTER_SITE`. The owner deletes the
  variable afterwards.
- The script that writes the forwarding pages and its browser tests are removed.
- The list of old addresses and its check stay, because those addresses keep leading here.

## Acceptance

- Without the variable, both sites are uploaded (`sites:publish-test`).
- Nothing in the repository names the variable (review of the change).
- Removing a listed page from a built site still fails `sites:links` (`sites:pages-test`).
