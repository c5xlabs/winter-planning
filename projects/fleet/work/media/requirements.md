# Visual evidence requirements

Requirements for `epic:media`.

## Attach a picture or a recording (product:attach-media)

An agent working a node-step attaches a screenshot or a short screen recording to it, with a caption saying what the
picture shows and which claim it backs up. Only images and video are accepted (`decision:media/accepted-formats`), and
anything else is refused with a reason the agent can act on.

Acceptance:

- An agent's screenshot appears on its node-step with its caption.
- An agent's recording appears on its node-step with its caption.
- A file that is not an image or a video is refused, and the agent is told why.

## See it where the work is judged (product:view-media)

The operator sees a chunk's media on the board beside the summary, the findings, and the commits of the node-step that
attached it. An image opens full size and a recording plays in the page, so the operator never downloads a file just to
look at it.

Acceptance:

- A node-step with media shows a thumbnail of each image and a poster frame of each recording.
- Opening an image shows it full size; opening a recording plays it in the page.
- The page stays usable on a phone.

## The operator chooses where media lives (product:media-storage)

The operator chooses, once for the hub, whether media is kept on the hub host's disk or in an object store they already
have, such as an S3 bucket or a service that speaks the same protocol (`decision:media/storage-backends`). Switching
later keeps media already stored where it is.

Acceptance:

- A hub configured for its own disk keeps media there and needs no cloud account.
- A hub configured for an object store keeps media there, and the bucket holds every file the board shows.
- Media stored before a switch still shows afterwards.

## The hub carries no weight it was not given (product:light-hub)

When media goes to an object store, a recording passes from the runner to the store without the hub ever holding it, so
the hub's disk and bandwidth do not grow with the fleet's media.

Acceptance:

- A hub backed by an object store shows no growth in its own disk use as a fleet attaches media.

## A budget the operator sets (product:media-budget)

The operator sets how large one piece of media may be, how much one chunk may attach, and how much one runner may upload
in a day, so a runaway agent recording everything cannot fill the store. An attachment over budget is refused with the
limit it hit, and the chunk keeps working.

Acceptance:

- An attachment over any limit is refused, and the agent is told which limit it exceeded.
- The board shows how much of its budget a chunk has used.

## Media ages out (product:media-expiry)

Media is kept for as long as the operator says and then let go. A chunk whose media has expired says so where the
pictures were, instead of showing a broken image (`decision:media/lifetime`).

Acceptance:

- Media older than the operator's policy is removed from wherever it was stored.
- An expired picture's place on the board says it expired and when.

## Only those who can see the chunk see its media (product:media-access)

Media is as private as the chunk it belongs to. A link to a picture that is copied out of the board stops working after
a short time, so a screenshot of an internal tool cannot leak through a pasted URL.

Acceptance:

- A person who cannot open the chunk cannot open its media.
- A copied media link stops working after a short time.

## Open questions

- **Product owner:** Whether a chunk that changes a user interface can be required to attach visual evidence before it
  passes its completion gate, or whether media is only ever optional evidence (`decision:media/required-evidence`).
- **Product owner:** Whether an operator wants a recording's length capped in seconds as well as in bytes.
