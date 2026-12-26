---
name: quick-start
external: github:c5xlabs/sites#12
depends-on:
  - front-page
---

# Make the front page's quick start true, and easy to copy

Repository: `c5xlabs/sites`. The approved page's quick start was written before the releases it leads to. Try each
command against the latest releases, correct what fails, and add the "Copy" buttons. Delivers
`product:front-page-quick-start`.

## Change

- The words "Workspace release" link to `https://github.com/c5xlabs/winter-workspace/releases/latest`. GitHub leads from
  there to the latest stable release, or to the list of releases while there is no stable one, so the page needs no
  version and no other text for that case.
- No version number appears in the quick start.
- A command that does not work with the latest release of its product is corrected to the smallest change that does, and
  the pull request says what failed and what replaced it. The sentences around the commands stay as approved.
- Each block of commands that has a "Copy" button in the design gets it, with the design's behaviour: it says "Copied",
  or selects the text when the browser refuses. A visitor without scripts sees no button.

## Acceptance

- The Linux install command, then the Workspace commands with two small repositories of the tester's own, run in order
  in an empty home directory and end with an environment. The pull request gives the versions tried and the output
  (`sites:manual`).
- The Fleet commands start a hub and a runner on the local machine, following the Fleet quick start for the install that
  the page links to. They never address another hub (`sites:manual`).
- Each button copies exactly the commands shown, works from the keyboard, and announces its result to a screen reader
  (`sites:manual`).
- The page still passes `sites:links`, `sites:pages`, and `sites:speed`.

## Out of scope

- Correcting the documentation's own quick starts. Report a fault in one in the pull request.
