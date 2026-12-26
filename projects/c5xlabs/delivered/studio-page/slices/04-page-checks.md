---
name: page-checks
external: github:c5xlabs/sites#4
depends-on:
  - studio-page
code:
  - sites/.github/workflows/ci.yml
---

# Check accessibility, speed, and link previews on every change

Repository: `c5xlabs/sites`. Only links and Markdown are checked today. Add the checks that the
[spec](../../../spec.md#flows) lists for a page that is to be published, and make them required. Delivers the first
acceptance of `product:studio-publishing`, and the proof of `product:accessible-pages`, `product:quick-on-a-phone`,
`product:link-previews`, and `product:no-trackers` for the studio site.

## Change

- `sites:pages` opens every page of a built site in a real browser and checks accessibility, link previews, requests,
  and that words and links survive without scripts. The sites are dark only, so each page is checked in that one
  appearance.
- `sites:speed` measures the front page as the spec states. It takes the median of three runs.
- Both take the site to check. CI runs them for the studio site only, because Winter's is not published yet.
- CI runs both on every push and pull request, and names in its output the page and the rule that failed. The matrix
  lists them, and `CONTRIBUTING.md` names the new check as required.

## Acceptance

- Both pass on the studio page as it is on `master`, in CI.
- Tests give `sites:pages` one page for each fault: too little contrast, a picture without a text equivalent, no
  description, a preview picture that is missing, a request to another host, and a link that only a script adds. It
  fails each one and names it (`sites:pages-test`, which this slice adds).
- `sites:speed` fails a page whose main picture is delayed by three seconds (`sites:pages-test`).

## Out of scope

- Making the check required in GitHub's settings, which the owner does once it exists.
- The documentation's pages, in `epic:docs-home`.
