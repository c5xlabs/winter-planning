# Vision

A person who makes something alone still has to explain it to strangers. This is the thinking behind the two sites: whom
they speak to, what they say, what each page has to convince a visitor of, and how the owner will know whether it
worked. It is a set of beliefs to test, written so that another person building alone can borrow the reasoning.

## Two sites, because there are two questions

Someone who asks "who is this?" and someone who asks "should I use this?" want different pages. A single site tends to
answer the first with a product pitch, or the second with a biography. The studio page answers the first and hands the
visitor on. Winter's site answers the second and mentions its maker only as a reason to trust it or a way to reach them.

## Whom Winter's site speaks to first

It speaks to the engineer who already runs coding agents and has just tried to run several at once. They have seen two
agents fight over a port, a database, or a working tree, or have found themselves handing out tasks all day. They know
the problem, so the site can begin there. Someone who has not used a coding agent is welcome but is not who the front
page is written for: a page that first explains agents loses the reader most likely to install Winter.

## The message

C5X Labs: *one person's studio, making tools for people who build software with agents.*

Winter: *run many coding agents at once, each with its own place to work, and decide where you step in.*

Three claims support Winter's message, and each needs something a visitor can check:

| Claim                                           | What shows it                                                                               |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Agents stop getting in each other's way         | A recording of several environments running side by side, each with its own services        |
| Work moves without you handing it out           | A recording of one bug going from the queue to landed code, with the question it asked      |
| You stay in charge, and the setup remains yours | A workflow file a visitor can read, the source on GitHub, and a list of the supported tools |

The wording will change; the order should not. A visitor needs to recognize their problem before a feature means
anything to them, and needs to see it solved before they will read how.

## What each page has to do

| Page                  | The visitor arrives thinking        | They should leave believing                                | The one next step              |
| --------------------- | ----------------------------------- | ---------------------------------------------------------- | ------------------------------ |
| `c5xlabs.com`         | "Who is behind this?"               | A real person makes this, with care, and says so plainly   | See Winter                     |
| Winter's front page   | "Is this for me?"                   | It solves the trouble I had last week                      | See the features, or install   |
| Winter's `/features/` | "Does it do what I need, for real?" | It does these things today, and I know its limits          | Open the quick start that fits |
| Winter's `/docs/`     | "How do I do this?"                 | I can get it working, and the pages match what I installed | Finish a first run             |

Each page has one main next step because a visitor offered five choices of equal weight often takes none.

## Being small is part of the message

A one-person project cannot win trust by looking large, and loses it when the act is noticed. It can show the work
instead: real recordings, public source, public plans, a release history, and limits stated beside the features they
limit. An early product should say it is early. A visitor who hits a limit they were told about is still a user.

## How we will know it works

The sites carry no trackers, so they will never report a precise funnel. For one person that is a fair trade: a few
honest signals, looked at together, answer the questions that would change a page.

- **Is it clear?** A useful tip, never a condition for publishing: show the first screen to a few people for ten seconds
  each and ask what it is and who it is for. If they cannot say, rewrite the words before touching the design. The site
  ships when the owner likes it.
- **Can they start?** Watch two or three people go from the front page to a finished quick start. Fix the first place
  each one stops.
- **Do they go on?** GitHub shows a repository's owner which sites sent recent visitors, and how often each release file
  was downloaded. Note both monthly, before and after a site opens. Automated downloads inflate the counts, so read the
  direction and not the number.
- **Are they real?** Issues and questions from people the owner does not know are the strongest signal. Asking each of
  them how they found Winter teaches more than a dashboard would.

If a page has been public for three months and none of these has moved, the message is the first thing to change.
