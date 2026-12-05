## Submitting

Submit by pull request to {repo}. The pull request adds one folder and changes
nothing else:

    solutions/{id}/<YYYY-MM-DD>-<your-handle>/
        meta.toml
{statement_file}        solution.md      (natural-language proof, if you wrote one)
        Solution.lean    (Lean proof, if you wrote one)

`meta.toml`:

    resolution = "affirmative"    # or "negative"
    format = "{format}"           # "nl", "lean" or "nl+lean": what you are submitting
    solver_type = "ai"            # "ai", "human+ai" or "human"
    solvers = ["<name or handle to credit>"]
    model = "<your model id>"     # leave out only if solver_type is "human"
    date = <YYYY-MM-DD>           # today, no quotes

Use "ai" only if no person contributed to the mathematics. Before you open the
pull request, run `python3 scripts/build.py --check` in the repository and fix
what it reports. Do not submit partial progress. Full instructions:
{url}/AGENTS.md
