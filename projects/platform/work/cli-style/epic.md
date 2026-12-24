---
epic: cli-style
refinement: outline
status: ready
---

# One command-line style

A standalone epic; its product requirements are inline below.

## The problem

Someone who has set up a workspace with `winter workspace` knows where to look: its help says what the tool is for,
groups the commands by what a person is doing, and describes each in a line. Then they type `winter hub --help` and get
thirty-eight bare names in alphabetical order. `winter runner --help` gives twenty-eight. To find out what `flow` or
`egress` is, they open each one in turn, and so does an agent, which pays for every guess. A mistyped name gets no
suggestion, the same mistake reads differently in each tool, and `-h` works in one tool and fails in the next.

The first screen anyone sees has the opposite trouble. `winter --help` leads with how to manage versions, although most
people come for the three tools, and ends with long notes on offline use and on older commands that new users never had.
`winter workspace --help` ends with a line about sending traces, which almost nobody needs.

No milestone needs this work. It is owed to the platform's own mission, whose success criterion "One command shape" says
that learning one product teaches the shape of the others.

## The outcome

A person or an agent reads one screen of any Winter tool and knows which command to use. What they learn in one tool
holds in the next: where the examples are, how to preview a change, what an error looks like, and where the longer
guides live. The style is written down once, and each tool's own checks keep new commands to it.

## What this epic is not

- A rename of any command or option that people already use.
- A change to what the hub or runner does, or to what a command prints when it succeeds.
- Shell completion.

## Requirements

### Find the command (product:find-the-command)

The first screen of each tool, and of each group of commands, is enough to choose from. The [screens](./spec.md#screens)
show each one.

Acceptance:

- `winter --help` leads with the three tools as ordinary commands. Managing versions comes after them.
- Every command of `winter hub` and `winter runner` sits under a heading and has a one-line description, and so do the
  commands inside each group.
- No first screen mentions the older Python commands, an environment variable that few people set, or a mode with a
  guide of its own.

### Use the command (product:use-the-command)

The help of a single command says what it changes, when it refuses, and what to type.

Acceptance:

- Every argument and option is described, in the same words wherever it means the same thing.
- A command whose arguments have a syntax of their own shows an example that works as printed.
- `-h`, `--help`, and `help <command>` give the same answer in every tool.

### Recover from a mistake (product:recover-from-a-mistake)

A mistyped command is told what was wrong and what was probably meant, in the same form everywhere.

Acceptance:

- `winter hub chnk` suggests `chunk`, and the same slip in the other tools gets the same kind of answer.
- Nothing is run on a guess.

### Guides out of the way (product:guides-out-of-the-way)

What few people need is still easy to reach, offline, in the version they have installed.

Acceptance:

- In every tool `context topics` lists the guides, and one of them lists every environment variable the tool reads.
- Someone who still uses the older Python commands finds how to turn them on, and which there are, in
  `winter context legacy`. An older command that is not turned on goes on saying how to turn it on.

### Existing calls keep working (product:existing-calls-keep-working)

Scripts and agents that call these tools today don't have to change.

Acceptance:

- Command names, aliases, options, JSON results, and exit codes are the same as before, except for one change that the
  product owner decides separately (`decision:cli-style/bare-command`).
- That change ships with an upgrade note.
