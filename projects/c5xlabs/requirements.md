# C5X Labs requirements

These bind every epic of the `c5xlabs` project.

## Honest about its size (product:honest-studio)

A visitor learns that C5X Labs is one person's studio and never has to discover it.

Acceptance:

- Each site names the owner or links to the page that does.
- No page shows an invented team, customer, testimonial, logo wall, or usage number.
- Winter's licence is described as its repositories describe it: source-available, with the licence linked.

## One walk from the studio to Winter (product:studio-to-winter)

A visitor who follows the studio page's link to Winter's site arrives in the scene they were just looking at, so the two
sites feel like one place.

Acceptance:

- The end of the studio page and the top of Winter's front page show the same picture, in the same place and size, under
  the same heading, on a phone and on a computer.
- Each page keeps its words and its way onward without the movement that joins them.

## Works for everyone (product:accessible-pages)

A visitor can use every page with a keyboard, a screen reader, or enlarged text, in the light or dark appearance their
device asks for.

Acceptance:

- Pages meet WCAG 2.2 level AA in both light and dark, checked before each change is published.
- Every image and video has a text equivalent, and no video plays with sound on its own.
- Movement stops for a visitor whose device asks for reduced motion.

## Quick on a phone (product:quick-on-a-phone)

A visitor on a phone with an ordinary mobile connection reads the page without waiting for its decoration.

Acceptance:

- The main content of each front page appears within 2.5 seconds on a simulated mid-range phone.
- Text and links work before any video loads, and when scripts are blocked.

## Recognizable when shared (product:link-previews)

A person who shares any page sees its title, description, and picture in the preview.

Acceptance:

- Every page has its own title and description, and a preview picture that a chat or social site can load.

## No trackers (product:no-trackers)

A visitor is not followed. The sites set no tracking cookies and load no analytics, advertising, or third-party fonts,
so they need no consent banner.

Acceptance:

- Opening any page sends requests only to the site itself and, once it exists, the shared asset address.

## Media without an asset host (product:media-until-assets)

Until `epic:shared-assets` is built, a visitor still sees pictures and short clips, and can open the full videos.

Acceptance:

- Pictures and short silent clips come from the site itself, in web-sized files of 2 MB or less.
- A full-length video is a still picture linking to the public product page that already plays it.
- Replacing those files with shared ones later changes no page's address.
