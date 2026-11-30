---
epic: media
refinement: outline
status: planned
---

# Visual evidence

A standalone epic; its requirements live in `requirements.md`.

## The problem

An agent that changed how a page looks can only say so in words. It can leave a summary, a finding, and a commit, and
the operator reading them has to take the visual claim on faith or go and run the branch themselves. Work whose value is
in how it looks or moves is the work an operator most needs to see, and today it is the work blizzard shows least. The
agent usually saw the result itself, through a browser it drove, and the picture it took dies with its session.

Keeping those pictures is not free. A screenshot is a few hundred kilobytes, a recording is megabytes, and a busy fleet
makes hundreds of them a day. A hub on a small cloud host cannot keep that much on its own disk, and its database is the
wrong place for it whatever the host. An operator running everything on one machine, though, has the disk and wants no
cloud account involved.

## The outcome

An agent attaches the screenshots and short recordings that back up its work, and the operator sees them on the board
next to the summary and the findings they support. The operator decides where those bytes live: on the hub host's own
disk, or in an object store they already pay for, such as an S3 bucket. A hub on a small host never carries the weight.
Media follows the same rules as everything else on the board: the operator sets how much a chunk may attach and how long
it is kept, and only people who can see the chunk can see its media.

## Left for later

- Expiry of media alongside every other class of exhaust belongs to `epic:retention`. This epic gives media a policy of
  its own and nothing more general.
- Opening the running application instead of a picture of it belongs to `epic:preview`.

## Depends on

- `product:retention-policy`, for the shape a media expiry policy takes.
