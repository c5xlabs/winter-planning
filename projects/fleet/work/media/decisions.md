# Visual evidence decisions

## Which stores media can live in (decision:media/storage-backends)

**Open.** Whether the first release offers the hub host's disk and any S3-compatible object store, or names further
providers, such as Google Cloud Storage or Azure Blob Storage, through their own protocols; it blocks
`product:media-storage`. **Decider:** product owner.

## Which formats are accepted (decision:media/accepted-formats)

**Open.** The image and video formats an agent may attach, and whether the runner converts others into them before
upload; it blocks `product:attach-media`. **Decider:** product owner.

## How long media is kept (decision:media/lifetime)

**Open.** Whether media is kept for a fixed time after its chunk closes, or for as long as the chunk's own records are
kept under `epic:retention`, and what the default is; it blocks `product:media-expiry`. **Decider:** product owner.

## Whether visual evidence can be required (decision:media/required-evidence)

**Open.** Whether a graph can make a node-step's completion depend on it having attached media, or whether media only
ever informs the reviewer. **Decider:** product owner.
