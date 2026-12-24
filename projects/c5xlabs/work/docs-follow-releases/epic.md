---
epic: docs-follow-releases
refinement: outline
status: planned
---

# Documentation that follows releases

A standalone epic.

## The problem

The documentation imports its reference from a pinned release, and a person has to remember to move the pin, so it falls
behind whenever releases come quickly.

## The outcome

When Winter, Winter Workspace, or Winter Fleet publishes a stable release, a pull request appears that updates that
product's documentation to it and lists the hand-written pages that name the old version. The owner reviews and merges
it. A release candidate updates the documentation only while a product has no stable release. A documentation fix still
publishes without waiting for a release.

## What this epic is not

It brings each release's documentation to the site and points out pages that may be out of date. What those pages should
say is planned in the product's own project.

## Depends on

- `epic:docs-home`, for the documentation's final address.
