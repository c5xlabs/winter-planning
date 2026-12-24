# Command-line style specification

For `epic:cli-style`. The style itself is `wctx:cli-help-levels` and the rules beside it in `winter-context:/cli/`; this
spec holds what each CLI prints under it.

## System

| CLI                           | Repository         | Command tree                                                        | Help comes from                          |
| ----------------------------- | ------------------ | ------------------------------------------------------------------- | ---------------------------------------- |
| `winter`                      | `winter`           | clap; the tools and older commands are routed before clap sees them | clap, plus one text block                |
| `winter workspace`            | `winter-workspace` | clap, walked one name at a time                                     | clap, plus its own grouped root list     |
| `winter hub`, `winter runner` | `winter-fleet`     | `projects/{hub,runner}-cli/commands.json`                           | `projects/fleet-cli-core/src/grammar.rs` |

What holds Fleet's text today, all under `./scripts/fleet-cli-check`:

| Holds                                                             | Where                                                                |
| ----------------------------------------------------------------- | -------------------------------------------------------------------- |
| Usage lines and usage errors equal to Click's                     | `tests/fleet-cli/{inventory,compare,refusals}.py`                    |
| Group help as bare names, and `--help` as the last option         | `tests/fleet-cli/{inventory,context}.py`                             |
| `--help` starting with `Usage: winter-hub` or `Usage: winter hub` | `scripts/fleet_{smoke,install}.py`, their guards, and `inventory.py` |

`scripts/fleet_formula.py` needs only a usage line somewhere. No test compares a command's description with Python's.

## Interfaces

### Screens

`winter --help`:

```text
Run the Winter tools and manage their versions

Usage: winter [OPTIONS] <COMMAND> [ARG]...

Tools:
  workspace  Manage a Winter workspace: repositories, environments, services
  hub        Steer a fleet of coding agents through its hub
  runner     Operate the machine that runs a fleet's agents

Versions:
  install    Install a version of a tool, or every version selected here
  use        Set or clear your default version of a tool
  update     Move your default versions to the latest stable releases
  current    Show the version of each tool that runs here, and why
  list       List installed versions, or the releases available for a tool
  which      Print the path of the executable a tool runs here
  run        Run one exact version of a tool, whatever is selected
  uninstall  Remove an installed version that is not selected

Help:
  help       Show the help of a command
  context    Read built-in guides by topic

Options:
  -v, --verbose  Report what the launcher does on stderr; give it before the command
      --offline  Use installed versions only; give it before the command [env: WINTER_OFFLINE]
  -h, --help     Print help
  -V, --version  Print version

Run 'winter <COMMAND> --help' for a command's details.
```

A development build adds a `Development:` group with `sample` before `Help:`.

`winter workspace --help`:

```text
Manage a Winter workspace

Usage: winter workspace [OPTIONS] <COMMAND>

Getting started:
  init        Create a workspace in the current directory
  setup       Reconcile workspace repositories and managed content
  dashboard   Launch the terminal dashboard

Feature environments:
  env         Manage feature environments
  provision   Install dependencies, create resources and load data
  service     Start, stop and inspect services

Working with changes:
  status      Show Git status across worktrees and repositories
  diff        Show changes across selected worktrees
  fetch       Fetch remote refs and fast-forward source checkouts
  pull        Fetch and integrate matched project worktrees
  push        Push commits to each worktree's upstream branch
  merge       Merge a local ref into selected repositories

Branch management:
  checkout    Move unpinned worktrees to a feature branch and track it
  connect     Track a branch on origin without moving worktrees
  disconnect  Remove upstream tracking without moving worktrees
  reset       Reset worktrees to a ref without changing upstream tracking
  restack     Rebase a stack of dependent branches

Workspace management:
  repo        Manage the repositories of the workspace
  standalone  Manage standalone repositories
  prune       Remove obsolete managed checkouts, links and agent files

Inspection and diagnostics:
  inspect     Inspect workspace paths, configuration, and state
  doctor      Check the workspace and report each result
  lint        Run the lint checks over projects, environments, or changed files
  plugin      Run a dashboard plugin's observation or action

Help:
  help        Show the help of a command
  context     Read built-in guides by topic

Options:
  -v, --verbose  Log at debug level on stderr
  -h, --help     Print help
  -V, --version  Print version

Run 'winter workspace <COMMAND> --help' for a command's details.
```

`winter hub --help`:

```text
Steer a fleet of coding agents through its hub

Usage: winter hub [OPTIONS] <COMMAND>

Getting started:
  login               Sign in to a hub and store the session on this machine
  logout              Sign out and revoke the stored session
  status              Show every chunk, the runners and the open questions

Work in progress:
  chunk               Create, steer and inspect chunks of work
  item                Write, edit and withdraw work items on the hub itself
  backlog             Show and order the chunks that are not ready to run
  queue               Show and order the chunks that are ready to run
  question            List and answer the questions agents ask
  decision            List and resolve the choices waiting for a person
  flow                Show what is landing on each branch and what waits

Recurring work and findings:
  routine             Define, run and measure repeatable pieces of work
  cadence             Schedule routines to run on a rhythm
  scope               Manage the areas of a project that routines sweep
  run                 Inspect the runs of routines
  finding             Review the problems that runs report
  garden-proposal     Review the improvements that runs propose

Projects and sources:
  project             Manage projects and what is linked to them
  repo                Manage the repositories that work lands in
  source              Manage the trackers that work items come from
  forge               Manage the code hosts the hub talks to
  credential          Manage what the hub signs in to a code host with
  secret              Store the secret values that credentials use

Graphs and settings:
  graph               Manage the graphs that chunks move through
  urgency             Define how urgent work can be, and in what order
  settings            Read and change the tenant's settings
  config              Apply, export and audit the configuration as a file

Runners:
  runner              Add, pause and retire runners
  runner-host         Add and retire the machines that hold runners

People and access:
  member              List members and change their roles
  invite              Invite people and withdraw invitations

Activity and exports:
  events              Read the log of what happened, newest first
  analytics           Count and cost what agents did
  egress              Check and repeat the export of data to files
  traces              Check and repeat the export of traces

Hub administration:
  tenant              Create, rename and delete tenants
  admin               Manage hub administrators and hub-wide settings
  rotate-signing-key  Replace the key that signs session tokens

Help:
  help                Show the help of a command
  context             Read built-in guides by topic

Options:
  -h, --help     Print help
  -V, --version  Print version

Run 'winter hub <COMMAND> --help' for a command's details.
```

`winter runner --help`:

```text
Operate the machine that runs a fleet's agents

Usage: winter runner [OPTIONS] <COMMAND>

Getting started:
  status        Show capacity, held work, open questions and escalations

Running and pausing:
  pause         Stop starting new agents until the runner is started again
  start         Clear a pause set on this machine
  tick          Ask the running host to complete one pass now
  clear-floor   Lift a usage-limit wait before its reset

Work held here:
  takeover      Continue a chunk's session yourself in this terminal
  requeue       Give a chunk another try after you have worked on it
  transcript    Read the transcripts of sessions run here

Setting up a host:
  add           Register a runner on this host
  retire        Take a runner out of service, keeping its history
  token         Replace a runner's token
  workspace     Manage the workspaces agents work in
  subscription  Manage the model subscriptions agents spend
  prompt        Install or clear the prompt agents get for a workspace
  settings      Read and change the host's settings

Checks and exports:
  selftest      Check that a coding harness works before leaving it alone
  traces        Check and repeat the export of traces

Inside an agent's session:
  work-items    Read a chunk's work items from their tracker
  chunk         Read the notes, answers and history of this chunk
  artifact      Submit and read the results of a step
  ask           Ask a person a question, then exit
  finding       Read the findings this chunk answers
  garden        Read this run's findings and earlier proposals
  scope         List the scopes of the project
  analytics     Read counts and costs over a window
  heartbeat     Report that the agent is alive; called by a hook
  session-end   Report that the session ended; called by a hook

Help:
  help          Show the help of a command
  context       Read built-in guides by topic

Options:
  -h, --help     Print help
  -V, --version  Print version

Run 'winter runner <COMMAND> --help' for a command's details.
```

`winter hub chunk --help`:

```text
Create, steer and inspect chunks of work

Usage: winter hub chunk [OPTIONS] <COMMAND>

Reading:
  list                List chunks with the status of each
  get                 Show a chunk: its status, place, runner, links and cost
  work-items          Show a chunk's work items as their trackers report them
  transcript          Read what agents did on a chunk, turn by turn

Creating and shaping:
  ingest              Create a chunk from work items
  group               Merge other chunks into one
  set                 Change a chunk's graph, defaults or urgency
  depend              Make a chunk wait until another is done
  release-dependency  Stop a chunk waiting for another

Moving work along:
  promote             Mark a chunk ready, so a runner may take it
  demote              Return a ready chunk to the backlog
  migrate             Move a chunk to another graph at its next step
  restart             Restart a chunk at a step now, in a new session
  requeue             Close an escalation and try the current step again
  detach              Take a chunk away from the runner that holds it

Pausing and ending:
  pause               Hold a chunk where it stands until it is resumed
  resume              Let a paused chunk go on
  done                Mark a chunk done, whatever its status
  stop                Abandon a chunk for good, keeping its record
  delete              Delete a chunk and withdraw its hub items

Options:
  -h, --help  Print help
```

The groups that hold groups of their own describe them so:

| Group                     | Summary                                               |
| ------------------------- | ----------------------------------------------------- |
| `hub admin settings`      | Read and change the hub-wide settings                 |
| `hub cadence chore`       | Add, change and remove the routines a cadence runs    |
| `hub chunk transcript`    | Read what agents did on a chunk, turn by turn         |
| `hub project check`       | Manage the checks a project runs before work lands    |
| `hub repo check`          | Manage the checks a repository runs before work lands |
| `hub routine scope`       | Choose the scopes a routine may sweep                 |
| `runner analytics counts` | Count what agents did over a window                   |
| `runner analytics spend`  | Add up what agents cost over a window                 |

### One command

`winter hub chunk ingest --help` today:

```text
Usage: winter hub chunk ingest [OPTIONS] POINTERS...

Ingest work items by token, minting a chunk.

Each POINTER is ``source:ref``, ``source#ref``, or a work item URL; a batch mints one chunk. Refused for an
unclaimed token, an unlinked source, a pointer another chunk holds, or an --urgency naming no live urgency.

Options:
  --project PROJECT         The project to mint the chunk in, by id or slug. Without it, the project the pointers' work sources are linked to; needed when they name none or disagree.
  --urgency URGENCY         The urgency the minted chunk takes, by id or slug (default: the tenant's default urgency).
  --json                    Print the raw response body as JSON.
  --tenant TENANT_ID        The tenant to act in, by id (default $WH_TENANT); needed only when you belong to several.
  --hub-url HUB_URL         Hub API base URL (default $WH_URL or http://127.0.0.1:8421).
  --help
```

And as proposed:

```text
Create a chunk from work items

All the items given become one chunk, which stays in the backlog until it is promoted. Refused when
no work source recognizes an item, when its source is linked to no project, or when another chunk
already holds it.

Usage: winter hub chunk ingest [OPTIONS] <POINTER>...

Arguments:
  <POINTER>...  A work item, as source:ref, source#ref or its URL

Options:
      --project <PROJECT>  The project to create the chunk in, by id or slug; needed when the items'
                           sources name none, or disagree
      --urgency <URGENCY>  How urgent the chunk is, by id or slug; the tenant's default when omitted
      --json               Print the result as one JSON document
  -h, --help               Print help

Target options:
      --tenant <TENANT_ID>  The tenant to act in; needed only when you belong to several
                            [env: WH_TENANT]
      --hub-url <URL>       The hub to call [env: WH_URL] [default: http://127.0.0.1:8421]

Examples:
  winter hub chunk ingest tracker#42
  winter hub chunk ingest tracker#42 tracker#43 --project web --urgency high

For guidance, run 'winter hub context work/prepare'.
```

### One error

`winter hub chnk`, exit 2, today:

```text
Usage: winter hub [OPTIONS]
Try 'winter hub --help' for help.

Error: No such command 'chnk'.
```

And as proposed, also exit 2:

```text
error: unknown command 'chnk'
tip: did you mean 'chunk'?
Usage: winter hub [OPTIONS] <COMMAND>
For help, run 'winter hub --help'.
```

### Launcher guides

`winter context` prints an overview naming the topics; `winter context <topic>` prints one. `context` and `help` are not
among the names the launcher forwards to the Python CLI, so neither takes a command from anyone.

| Topic        | Holds                                                                                                                                                                  |
| ------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `offline`    | `--offline` and `WINTER_OFFLINE` with its accepted values; that no release source is contacted and only cached releases are used; that the flag never reaches the tool |
| `legacy`     | `enable-legacy-winter = true` in `.winter/config.toml`; the forwarded command names; `--winter=PATH`; `winter init`; that `winter workspace` replaces them             |
| `variables`  | Every variable the launcher reads, from `README.md` and the two above                                                                                                  |
| `exit-codes` | Each code the launcher returns itself, and that a tool's own code passes through                                                                                       |

`winter help workspace env` runs `winter workspace env --help`; for the launcher's own commands, `help` prints their
help itself.

### Fleet's command table

A root and each group get an entry in `commands.json` beside the commands, so a group can't be added without its text:

```jsonc
"groups": {
  "": { "summary": "Steer a fleet of coding agents through its hub",
        "headings": [ { "name": "Getting started", "commands": ["login", "logout", "status"] } /* … */ ] },
  "chunk": { "summary": "Create, steer and inspect chunks of work", "headings": [ /* … */ ] },
  "chunk transcript": { "summary": "Read what agents did on a chunk, turn by turn", "commands": ["list", "get"] }
},
"commands": { "chunk ingest": { "summary": "Create a chunk from work items" /* , area, help, params as today */ } }
```

Loading refuses a visible command that no heading or list of its group names, a name with no command, and a missing
summary. `help` and `context` are added by the loader, as `context` is today. Everything that reads the file follows its
new shape in the same change: `codegen/mod.rs`, `context/tests.rs`, `tests/support/client_commands.py`,
`tests/guards/test_operation_owners.py`, and `tests/fleet-cli/`.

### Commands other epics add

Each lands with a summary, under the heading given here. Whichever change lands second adds the placement.

| Epic                         | Commands                               | Heading                      |
| ---------------------------- | -------------------------------------- | ---------------------------- |
| `epic:fleet/access-model`    | `role`, `identity`, `verb`, `handover` | People and access            |
| `epic:fleet/access-model`    | `chunk acts`                           | Reading, in `hub chunk`      |
| `epic:fleet/access-keys`     | `key`                                  | People and access            |
| `epic:fleet/mcp-server`      | `connection`                           | People and access            |
| `epic:fleet/sentinel-agents` | `sentinel`                             | Recurring work and findings  |
| `epic:fleet/agent-access`    | Options on existing commands           | Their commands' own headings |

### The check

```text
scripts/cli-conformance.py [--skip ASSERTION]... -- COMMAND...      # COMMAND is one CLI, such as target/debug/winter-hub
```

One file for Python 3.11 with no dependencies. It finds the tree from printed help, so it needs nothing from the CLI's
source. It makes the assertions `wctx:cli-conformance` lists, prints one `<command path>: <assertion>: <what is wrong>`
line per failure, and exits 1 when there is any.

It runs only forms that can't act: `-h`, `--help`, `help`, a bare root or group, `context`, a misspelled name, and each
example with `--help` appended. Every run has an empty home and working directory, no inherited `WINTER_`, `WH_`, `WR_`,
or `BLIZZARD_` variable, and service addresses on a closed loopback port. `--skip` takes an assertion's name, so a known
gap stays visible in the caller.

Another repository fetches the file at a pinned commit and digest, beside the other tools it pins.
