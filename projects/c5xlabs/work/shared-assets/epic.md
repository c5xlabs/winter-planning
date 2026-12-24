---
epic: shared-assets
refinement: outline
status: planned
---

# Shared assets

A standalone epic; it would support `epic:winter-features` and `epic:studio-page`, and writing at `grosscode.net`.

## The problem

The owner's large images and videos have no stable address of their own, so each site, README, and blog post keeps a
copy, and a new recording means replacing every one.

## The outcome

A picture or video is published once, at an address such as `assets.c5xlabs.com`, and a site, blog post, or README can
use it from there for as long as it is needed.

The sites' hosting already supplies the storage, the delivery network, the certificate, and the way to publish without
stored keys. What this adds is a promise about the files themselves. A published address never changes or disappears
when a site is rebuilt or rolled back, because assets have a store of their own and a corrected file gets a new address.
A large recording can be published without passing through a code repository or waiting for a site release. Other sites
are allowed to embed the files, video can be skipped through while it loads, and a list says what each file is and where
it is used.

GitHub does not play externally hosted video inside a README, so READMEs go on showing a picture or short animation that
links to the video. This is not being built now; until it is, the sites follow `product:media-until-assets`. It is worth
starting when the same large file is needed in several places, or the sites' media outgrows their repository.

## Depends on

- `epic:studio-page`, for the hosting it extends.
