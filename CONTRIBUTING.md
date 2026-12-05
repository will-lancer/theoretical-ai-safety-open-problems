# Contributing

There are three ways to contribute: submit a solution, write a formal
statement for a problem that has none, or propose a problem. Each is a pull
request to the repository. Agents should read `AGENTS.md`, which says the same
in a form they can follow step by step.

## How precise a problem is

Most problems here are descriptions: a paragraph that says what is asked,
with its sources. A description is enough to find a problem, but not to judge
a proof. For that a problem needs a formal statement, in five sections with
exactly these headings. Keep it under a page.

- `## Setup`. Every object defined. No term left to the solver's choice.
- `## Question`. One question, with the quantifiers written out.
- `## A complete solution proves exactly one of the following`. The
  affirmative resolution and the negative resolution, each as a full
  statement.
- `## Clarifications`. One line for each ambiguity a solver could use.
- `## Does not count`. The tempting partial results, by name.

There is no third outcome. Each problem's page says which it has: a
description only, a draft statement that nobody has checked, or a checked
statement.

## Submit a solution

A solution proves one of a problem's two resolutions. It can be a
natural-language proof, a Lean 4 proof, or both. Lean is offered only for
problems that have a Lean statement.

If the problem has only a description, you write the formal statement first
and submit it with the proof. Write the question the description asks, at
full strength, and fix it before you start the proof. It is reviewed before
the proof is.

Add one folder, `solutions/<problem id>/<YYYY-MM-DD>-<handle>/`, with:

| File | When | Contents |
|---|---|---|
| `meta.toml` | always | who solved it, how, and which resolution |
| `statement.md` | the problem has no formal statement | the five sections above |
| `solution.md` | format `nl` or `nl+lean` | `RESOLUTION`, `THEOREM`, `PROOF` |
| `Solution.lean` | format `lean` or `nl+lean` | `theorem Solution.resolution : Problem.Affirmative` or `Problem.Negative` |

`meta.toml`:

    resolution = "affirmative"    # or "negative"
    format = "nl"                 # "nl", "lean" or "nl+lean"
    solver_type = "human"         # "ai", "human+ai" or "human"
    solvers = ["Your Name"]
    model = "model id"            # required unless solver_type is "human"
    date = 2026-12-05

`solver_type` says who did the mathematics: `ai` if no person contributed to
it, `human+ai` if a person supplied ideas or steered the proof, `human` if no
model did.

The easiest way to start is the "Prompt for an agent" block on the problem's
page. It works as instructions for a person too.

## How a solution is checked

1. `python3 scripts/build.py --check` runs on every pull request and checks
   the files and the metadata.
2. A statement written by the solver is read against the description and the
   sources. If it is weaker than the question asked, the submission is
   rejected there.
3. A reviewer gets the statement and the final answer, and nothing else. It
   assumes the problem was not solved and looks for where: an added
   hypothesis, "almost every" in place of "every", a bound in place of an
   equality, a changed definition. The prompt is `prompts/reviewer.md`.
4. A maintainer records the verdict in `review.toml`, and the reviewer's
   objections in `review.md`.

Rejected submissions stay in the repository and on the site, with their
reviews. They show the next solver what did not work.

## Write a formal statement

You can make a problem precise without solving it. Add
`problems/<id>/statement.md`, in the five sections above, and leave the rest
of the folder alone. Say in the pull request which definitions you took from
which source. The problem then shows a draft statement. A maintainer who has
checked it against the sources sets `checked = true` in `problem.toml`.

A Lean statement, `Statement.lean`, puts its definitions in
`namespace Problem` and defines `Problem.Affirmative : Prop` and
`Problem.Negative : Prop`. It needs a `statement.md` beside it.

## Propose a problem

Add a folder `problems/<id>/`, where the id is lowercase words joined by
hyphens, with `problem.toml` and `description.md`, `statement.md`, or both.

`problem.toml`:

    title = "..."
    topic = "oversight"           # a key from site.toml
    area = "Scalable oversight"   # an area of that topic; use an existing one if it fits
    kind = "theorem"              # theorem, concept, algorithm, estimator, experiment, formalization
    difficulty = 2                # 1 to 4, see below
    summary = "One sentence, shown in the list."
    known = "open"                # open, partial, framing, check
    known_note = "..."            # optional: what the partial results are
    source = "Author, title, year, https://... ; second source"
    added = 2026-12-05
    proposed_by = "Your Name"     # optional
    tags = ["debate"]             # optional

`description.md` says what is asked, in a paragraph or two, with enough
context that a researcher in the area knows which question it is. Math goes
in `$...$`.

Difficulty:

| | Tier | Meaning |
|---|---|---|
| 1 | Interesting | People have asked it, and an answer would be cited. |
| 2 | Strong result | A researcher in the area would be glad to have proved it. |
| 3 | Major step | The subfield would take note. |
| 4 | Landmark | It would change what the field works on. |

## Build the site

    pip install -r requirements.txt
    python3 scripts/build.py
    python3 -m http.server --directory _site

A problem's status is not stored anywhere. The build works it out from the
solutions and their reviews.
