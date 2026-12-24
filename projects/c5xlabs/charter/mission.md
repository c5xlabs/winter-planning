# Mission

This is the project for C5X Labs itself: its public presence, its brand, and the assets its sites and products share.
C5X Labs is one person's studio, where Paul Gross builds Winter and publishes it for other people to use. The project
serves the person who has heard of C5X Labs or Winter and wants to know what it is, who makes it, and how to start.

Its first work is two websites. `c5xlabs.com` is the studio's own page, small and striking. `winter.c5xlabs.com` is
Winter's site, with its features on the front pages and its documentation beneath them.

| Site                 | Who arrives                                                                                                     | Pages                                                    | What they do next                                                                  | Where the content comes from                                                                            | How it stays current                                                                          |
| -------------------- | --------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `c5xlabs.com`        | `persona:first-time-visitor`, from a GitHub profile, a post, or a search                                        | One page, and a not-found page                           | Go to Winter; or read the owner's writing at `grosscode.net`                       | Written for the page; product names and one-line descriptions match each product's README               | It names products and never versions, so it changes only when a product is added or renamed   |
| `winter.c5xlabs.com` | `persona:first-time-visitor`, then `persona:senior-se` and `persona:harness-engineer` deciding whether to adopt | Front page, `/features/`, `/docs/`, and a not-found page | Install Winter and follow a quick start; or read the source and releases on GitHub | Features from the product READMEs and their public demos; documentation from the products' own releases | Documentation follows each stable release; a feature is shown only once a release contains it |

The message, and what each page should convince a visitor of, are in the [vision](./vision.md).

## What belongs to the products

What a product does, and what its documentation has to explain, is planned in that product's own project: `platform`,
`workspace`, or `fleet`. This project owns the sites that publish it: their look, structure, hosting, and publishing. A
gap in Winter Fleet's documentation is therefore Fleet's work, and a page that is hard to find or read on a phone is
work here.

## Scope filter

Work belongs in this project when it concerns how C5X Labs presents itself, or how its sites publish what the products
supply. Something belongs on a site when it helps a visitor understand what C5X Labs makes, judge whether a product
suits them, or start using it, and when one person can keep it true. It does not belong if it needs regular upkeep
nobody has agreed to do, or repeats what a product's repository, its documentation, or the owner's blog already says
better.

## Success criteria

1. **Who and what, at a glance.** `persona:first-time-visitor` can say who is behind C5X Labs and what Winter is for
   after reading one screen of either site on a phone.
2. **A short road to a first run.** `persona:senior-se` gets from Winter's front page to a working quick start without
   leaving the site to search for it.
3. **Documentation that matches the tool.** `persona:harness-engineer` finds the commands and settings of the release
   they installed, and each product's section says which version it describes.
4. **Links that last.** An address that `persona:harness-engineer` saved keeps leading to the same subject when a site
   moves.

## Non-goals

- **Looking like a bigger company.** There is no invented team, customer, testimonial, or number, and no "we" that hides
  one person.
- **A second blog.** Writing stays at `grosscode.net`; the sites link to it.
- **An application.** There are no accounts, forms, comments, or payments, and nothing that needs a server of its own.
- **A content system.** Pages are files in a repository, changed by pull request like everything else.
