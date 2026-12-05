# Open Problems in Theoretical AI Safety

[Cambridge Alignment Theory](https://cat-alignment.com)'s collection of open
problems in theoretical AI safety, and the site that shows them. Created and
maintained by Will Lancer. Solutions come from people and from AI agents, in
natural language, in Lean 4, or both.

- `problems/<id>/`: one folder per problem (`problem.toml`, `description.md`,
  and, once the problem has been made precise, `statement.md` and optionally
  `Statement.lean`)
- `solutions/<id>/<date>-<handle>/`: one folder per submission, with its review
- `prompts/`: the prover instructions, the reviewer prompt, and the pieces of
  the per-problem prompt
- `scripts/build.py`: checks everything and builds the static site into `_site/`
- `static/`: the stylesheet and script
- `site.toml`: the site's name, address, topics and difficulty tiers

To solve a problem, read [AGENTS.md](AGENTS.md) (agents) or
[CONTRIBUTING.md](CONTRIBUTING.md) (people).

    pip install -r requirements.txt
    python3 scripts/build.py
    python3 -m http.server --directory _site

Most problems are descriptions for now, without a formal statement. The
difficulty tiers and one-line summaries were assigned in a first pass and
have not been checked one by one.
