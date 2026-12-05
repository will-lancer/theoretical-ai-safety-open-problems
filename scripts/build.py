#!/usr/bin/env python3
"""Validate the problems and solutions, then build the static site into _site/.

    python3 scripts/build.py           # validate, then build
    python3 scripts/build.py --check   # validate only

The repository is the database:

    problems/<id>/problem.toml      what the problem is about, tier, sources
                  description.md    the problem in words
                  statement.md      the formal statement, in five parts (optional)
                  Statement.lean    the same in Lean 4 (optional)
    solutions/<id>/<YYYY-MM-DD>-<handle>/meta.toml, solution.md, Solution.lean,
                  statement.md (only when the problem has none), review.toml,
                  review.md

A problem has a description, a formal statement, or both. Without a formal
statement it is "informal": a solver first has to write the statement. With
one it is a "draft" until a maintainer sets `checked = true`.

A problem's status is never written down. It is worked out from its solutions:
solved if one has an accepting review, under review if one has no review yet,
unsolved otherwise.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import re
import shutil
import sys
import tomllib
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ATTEMPT = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9]+(-[a-z0-9]+)*$")
URL = re.compile(r"https?://[^\s;,<>\])]+")
SECTIONS = [
    "Setup",
    "Question",
    "A complete solution proves exactly one of the following",
    "Clarifications",
    "Does not count",
]
FORMATS = {
    "nl+lean": "Natural language + Lean",
    "nl": "Natural language",
    "lean": "Lean",
}
SOLVER_TYPES = {"ai": "AI", "human+ai": "human + AI", "human": "human"}
CHECKS = {"lean": "Lean", "reviewer": "AI reviewer", "human": "human referee"}
KINDS = {
    "theorem": "Theorem",
    "concept": "Concept",
    "algorithm": "Algorithm",
    "estimator": "Estimator",
    "experiment": "Experiment",
    "formalization": "Formalization",
}
KNOWN = {
    "open": "Open",
    "partial": "Partial results exist",
    "framing": "Open. The question was stated loosely in the source and is sharpened here",
    "check": "Possibly solved already. Check the literature first",
}
STAGES = {
    "formal": "Formal statement",
    "draft": "Draft statement",
    "informal": "Description only",
}
ALLOWED_PROBLEM_FILES = {"problem.toml", "description.md", "statement.md", "Statement.lean"}
ALLOWED_SOLUTION_FILES = {
    "meta.toml",
    "statement.md",
    "solution.md",
    "Solution.lean",
    "review.toml",
    "review.md",
}

errors: list[str] = []


def err(where: Path | str, message: str) -> None:
    if isinstance(where, Path):
        where = where.relative_to(ROOT)
    errors.append(f"{where}: {message}")


def e(text: object) -> str:
    return html.escape(str(text), quote=True)


def key_of(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


# ---------------------------------------------------------------- loading


def read_toml(path: Path) -> dict | None:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        err(path, "file is missing")
    except tomllib.TOMLDecodeError as exc:
        err(path, f"not valid TOML ({exc})")
    return None


def need(data: dict, key: str, kind: type, where: Path) -> bool:
    if key not in data:
        err(where, f"`{key}` is missing")
        return False
    if not isinstance(data[key], kind) or isinstance(data[key], bool) and kind is int:
        err(where, f"`{key}` must be {kind.__name__}")
        return False
    return True


def load_site() -> dict:
    site = read_toml(ROOT / "site.toml") or {}
    site["url"] = site.get("url", "").rstrip("/")
    site["repo"] = site.get("repo", "").rstrip("/")
    site["tiers"] = {i + 1: t for i, t in enumerate(site.get("difficulty", []))}
    # A version taken from the contents of static/, added to asset addresses so
    # a browser never pairs a new page with an old stylesheet.
    digest = hashlib.sha256()
    for path in sorted((ROOT / "static").iterdir()):
        digest.update(path.read_bytes())
    site["v"] = digest.hexdigest()[:8]
    return site


def check_statement(text: str, where: Path) -> None:
    headings = re.findall(r"^## (.+?)\s*$", text, flags=re.M)
    if headings != SECTIONS:
        err(
            where,
            "must have exactly these `## ` headings, in this order: " + " / ".join(SECTIONS),
        )


def load_problems(site: dict) -> dict[str, dict]:
    problems: dict[str, dict] = {}
    for folder in sorted((ROOT / "problems").iterdir()):
        if not folder.is_dir():
            continue
        slug = folder.name
        if not SLUG.match(slug):
            err(folder, "folder name must be lowercase words joined by hyphens")
            continue
        for extra in sorted(p.name for p in folder.iterdir()):
            if extra not in ALLOWED_PROBLEM_FILES and not extra.startswith("."):
                err(folder / extra, "unexpected file in a problem folder")
        meta_path = folder / "problem.toml"
        meta = read_toml(meta_path)
        if meta is None:
            continue
        ok = all(
            [
                need(meta, "title", str, meta_path),
                need(meta, "topic", str, meta_path),
                need(meta, "area", str, meta_path),
                need(meta, "difficulty", int, meta_path),
                need(meta, "kind", str, meta_path),
                need(meta, "summary", str, meta_path),
                need(meta, "added", dt.date, meta_path),
            ]
        )
        if not ok:
            continue
        if meta["topic"] not in site["topics"]:
            err(meta_path, f"`topic` must be one of {', '.join(site['topics'])}")
            continue
        if meta["difficulty"] not in site["tiers"]:
            err(meta_path, f"`difficulty` must be 1 to {len(site['tiers'])}")
            continue
        if meta["kind"] not in KINDS:
            err(meta_path, f"`kind` must be one of {', '.join(KINDS)}")
            continue
        known = meta.get("known", "open")
        if known not in KNOWN:
            err(meta_path, f"`known` must be one of {', '.join(KNOWN)}")
            continue
        tags = meta.get("tags", [])
        if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
            err(meta_path, "`tags` must be a list of strings")
            continue
        source = meta.get("source", "")
        if not isinstance(source, str):
            err(meta_path, "`source` must be one string; separate references with ` ; `")
            continue

        description_path = folder / "description.md"
        statement_path = folder / "statement.md"
        description = (
            description_path.read_text(encoding="utf-8").strip() + "\n"
            if description_path.exists()
            else None
        )
        statement = (
            statement_path.read_text(encoding="utf-8").strip() + "\n"
            if statement_path.exists()
            else None
        )
        if description is None and statement is None:
            err(folder, "needs description.md, statement.md, or both")
            continue
        if statement is not None:
            check_statement(statement, statement_path)

        lean_path = folder / "Statement.lean"
        lean = lean_path.read_text(encoding="utf-8") if lean_path.exists() else None
        if lean is not None:
            if statement is None:
                err(lean_path, "a Lean statement needs a statement.md beside it")
            for name in ("Affirmative", "Negative"):
                if not re.search(rf"^\s*def {name}\b", lean, flags=re.M):
                    err(lean_path, f"must define `Problem.{name}`")
            if "namespace Problem" not in lean:
                err(lean_path, "definitions must sit in `namespace Problem`")

        if statement is None:
            stage = "informal"
        elif meta.get("checked") is True:
            stage = "formal"
        else:
            stage = "draft"

        problems[slug] = {
            "id": slug,
            "ref": str(meta.get("ref", "")),
            "title": meta["title"],
            "topic": meta["topic"],
            "topic_name": site["topics"][meta["topic"]],
            "area": meta["area"],
            "area_key": key_of(meta["area"]),
            "kind": meta["kind"],
            "known": known,
            "known_note": str(meta.get("known_note", "")),
            "tags": tags,
            "difficulty": meta["difficulty"],
            "difficulty_name": site["tiers"][meta["difficulty"]]["name"],
            "summary": meta["summary"],
            "added": meta["added"],
            "proposed_by": meta.get("proposed_by", ""),
            "placeholder": bool(meta.get("placeholder", False)),
            "source": source,
            "description": description,
            "statement": statement,
            "stage": stage,
            "lean": lean,
            "solutions": [],
        }
    return problems


def load_solutions(problems: dict[str, dict]) -> None:
    base = ROOT / "solutions"
    if not base.exists():
        return
    for pfolder in sorted(base.iterdir()):
        if not pfolder.is_dir():
            continue
        if pfolder.name not in problems:
            err(pfolder, "no problem with this id")
            continue
        problem = problems[pfolder.name]
        for folder in sorted(pfolder.iterdir()):
            if not folder.is_dir():
                continue
            if not ATTEMPT.match(folder.name):
                err(folder, "folder name must be <YYYY-MM-DD>-<handle>")
                continue
            for extra in sorted(p.name for p in folder.iterdir()):
                if extra not in ALLOWED_SOLUTION_FILES and not extra.startswith("."):
                    err(folder / extra, "unexpected file in a solution folder")
            meta_path = folder / "meta.toml"
            meta = read_toml(meta_path)
            if meta is None:
                continue
            ok = all(
                [
                    need(meta, "resolution", str, meta_path),
                    need(meta, "format", str, meta_path),
                    need(meta, "solver_type", str, meta_path),
                    need(meta, "solvers", list, meta_path),
                    need(meta, "date", dt.date, meta_path),
                ]
            )
            if not ok:
                continue
            if meta["resolution"] not in ("affirmative", "negative"):
                err(meta_path, '`resolution` must be "affirmative" or "negative"')
                ok = False
            if meta["format"] not in FORMATS:
                err(meta_path, '`format` must be "nl", "lean" or "nl+lean"')
                ok = False
            if meta["solver_type"] not in SOLVER_TYPES:
                err(meta_path, '`solver_type` must be "ai", "human+ai" or "human"')
                ok = False
            if not meta["solvers"] or not all(
                isinstance(s, str) and s.strip() for s in meta["solvers"]
            ):
                err(meta_path, "`solvers` must be a list of at least one name")
                ok = False
            if meta.get("solver_type") != "human" and not meta.get("model"):
                err(meta_path, "`model` is required unless solver_type is \"human\"")
                ok = False
            if not ok:
                continue

            has_nl = "nl" in meta["format"]
            has_lean = "lean" in meta["format"]
            nl_path, lean_path = folder / "solution.md", folder / "Solution.lean"
            if has_nl != nl_path.exists():
                err(nl_path, f"format \"{meta['format']}\" and this file disagree")
            if has_lean != lean_path.exists():
                err(lean_path, f"format \"{meta['format']}\" and this file disagree")
            if has_lean and problem["lean"] is None:
                err(meta_path, "this problem has no Lean statement to prove")

            review = None
            review_path = folder / "review.toml"
            if review_path.exists():
                review = read_toml(review_path)
                if review is not None:
                    good = need(review, "verdict", str, review_path) and need(
                        review, "date", dt.date, review_path
                    )
                    if good and review["verdict"] not in ("accept", "reject"):
                        err(review_path, '`verdict` must be "accept" or "reject"')
                        good = False
                    checks = review.get("checks", [])
                    if not isinstance(checks, list) or any(
                        c not in CHECKS for c in checks
                    ):
                        err(review_path, "`checks` may hold: " + ", ".join(CHECKS))
                        good = False
                    if not good:
                        review = None
            review_md = folder / "review.md"

            # A problem with no formal statement gets one from its solver.
            proposed_path = folder / "statement.md"
            proposed = (
                proposed_path.read_text(encoding="utf-8").strip() + "\n"
                if proposed_path.exists()
                else None
            )
            if problem["statement"] is None and proposed is None:
                err(proposed_path, "this problem has no formal statement, so the solution must bring one")
            if problem["statement"] is not None and proposed is not None:
                err(proposed_path, "this problem already has a formal statement")
            if proposed is not None:
                check_statement(proposed, proposed_path)

            problem["solutions"].append(
                {
                    "id": folder.name,
                    "problem": problem["id"],
                    "resolution": meta["resolution"],
                    "format": meta["format"],
                    "solver_type": meta["solver_type"],
                    "solvers": [s.strip() for s in meta["solvers"]],
                    "model": meta.get("model", ""),
                    "harness": meta.get("harness", ""),
                    "tokens": meta.get("tokens"),
                    "notes": meta.get("notes", ""),
                    "date": meta["date"],
                    "statement": proposed,
                    "nl": nl_path.read_text(encoding="utf-8") if nl_path.exists() else None,
                    "lean": lean_path.read_text(encoding="utf-8")
                    if lean_path.exists()
                    else None,
                    "verdict": review["verdict"] if review else "pending",
                    "checks": review.get("checks", []) if review else [],
                    "reviewer": review.get("reviewer", "") if review else "",
                    "review_date": review["date"] if review else None,
                    "review_md": review_md.read_text(encoding="utf-8")
                    if review_md.exists()
                    else None,
                }
            )

    for problem in problems.values():
        sols = sorted(problem["solutions"], key=lambda s: (s["date"], s["id"]))
        problem["solutions"] = sols
        accepted = [s for s in sols if s["verdict"] == "accept"]
        pending = [s for s in sols if s["verdict"] == "pending"]
        problem["solution"] = accepted[0] if accepted else None
        if accepted:
            problem["status"] = "solved"
            problem["status_key"] = "solved-" + accepted[0]["solver_type"].replace("+", "-")
            problem["status_label"] = f"Solved ({SOLVER_TYPES[accepted[0]['solver_type']]})"
        elif pending:
            problem["status"] = problem["status_key"] = "review"
            problem["status_label"] = "Under review"
        else:
            problem["status"] = problem["status_key"] = "unsolved"
            problem["status_label"] = "Unsolved"


# ---------------------------------------------------------------- sources


def source_items(source: str) -> list[str]:
    return [s.strip() for s in re.split(r"\s*;\s+", source) if s.strip()]


def source_html(item: str) -> str:
    """One reference as HTML, with each address turned into a link."""
    out, last = "", 0
    for m in URL.finditer(item):
        url = m.group(0).rstrip(".")
        host = urlsplit(url).netloc.removeprefix("www.")
        out += e(item[last : m.start()]) + f'<a href="{e(url)}">{e(host)}</a>'
        last = m.start() + len(url)
    return out + e(item[last:])


def known_text(p: dict) -> str:
    text = KNOWN[p["known"]] + "."
    if p["known_note"]:
        text += " " + p["known_note"].rstrip(".") + "."
    return text


def problem_markdown(site: dict, p: dict) -> str:
    """The whole problem as one Markdown file, for people and agents alike."""
    parts = [f"# {p['title']}"]
    facts = [
        f"- Id: `{p['id']}`" + (f" (list reference {p['ref']})" if p["ref"] else ""),
        f"- Topic: {p['topic_name']} / {p['area']}",
        f"- Kind: {KINDS[p['kind']].lower()}",
        f"- Difficulty: {p['difficulty']} of {len(site['tiers'])}, {p['difficulty_name'].lower()}",
        f"- Status: {p['status_label'].lower()}",
        f"- Statement: {STAGES[p['stage']].lower()}",
        f"- What is known: {known_text(p)}",
    ]
    parts.append("\n".join(facts))
    if p["description"]:
        parts.append("## Description\n\n" + p["description"].strip())
    if p["source"]:
        parts.append("## Sources\n\n" + "\n".join(f"- {s}" for s in source_items(p["source"])))
    if p["statement"]:
        note = (
            "This formal statement is a draft. No maintainer has checked it against the sources yet.\n\n"
            if p["stage"] == "draft"
            else ""
        )
        parts.append("# Formal statement\n\n" + note + p["statement"].strip())
    return "\n\n".join(parts) + "\n"


# ---------------------------------------------------------------- prompts


def read_prompt(name: str) -> str:
    return (ROOT / "prompts" / name).read_text(encoding="utf-8").strip()


def modes_for(problem: dict) -> list[str]:
    return ["nl+lean", "nl", "lean"] if problem["lean"] else ["nl"]


def mode_file(mode: str) -> str:
    return mode.replace("+", "-")


def prompt_for(site: dict, problem: dict, mode: str) -> str:
    p = problem
    parts = [
        f"# {p['title']}",
        f"Problem `{p['id']}` from {site['name']}.\n{site['url']}/problems/{p['id']}/",
    ]
    background = []
    if p["description"]:
        background.append(p["description"].strip())
    background.append("What is known: " + known_text(p))
    if p["source"]:
        background.append("Sources:\n" + "\n".join(f"- {s}" for s in source_items(p["source"])))

    if p["statement"] is None:
        parts.append("## Description\n\n" + "\n\n".join(background))
        parts.append("---")
        parts.append(read_prompt("formalize.md"))
    else:
        if p["description"]:
            parts.append("## Background (not part of the statement)\n\n" + "\n\n".join(background))
        parts.append(p["statement"].strip())
        if "lean" in mode:
            parts.append("## Lean statement\n\n```lean\n" + p["lean"].strip() + "\n```")
        if p["stage"] == "draft":
            parts.append(read_prompt("draft-note.md").replace("{id}", p["id"]))
        parts.append("---")
    parts.append(read_prompt("prover.md"))
    parts.append(read_prompt(f"mode-{mode_file(mode)}.md"))
    statement_file = (
        "        statement.md     (the formal statement you wrote, in the five-part form)\n"
        if p["statement"] is None
        else ""
    )
    submit = (
        read_prompt("submit.md")
        .replace("{statement_file}", statement_file)
        .replace("{id}", p["id"])
        .replace("{repo}", site["repo"])
        .replace("{url}", site["url"])
        .replace("{format}", mode)
    )
    parts.append(submit)
    return "\n\n".join(parts) + "\n"


def dispatch_prompt(site: dict) -> str:
    return (
        read_prompt("dispatch.md").replace("{url}", site["url"]).replace("{repo}", site["repo"])
        + "\n"
    )


# ---------------------------------------------------------------- markdown


def make_markdown():
    from markdown_it import MarkdownIt
    from mdit_py_plugins.dollarmath import dollarmath_plugin

    # html=False: raw HTML in a problem or a submitted solution is shown as
    # text, never run.
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    md.use(dollarmath_plugin, allow_space=True, allow_digits=True, double_inline=True)

    def inline(self, tokens, idx, options, env):
        return f'<span class="math" data-math="inline">{e(tokens[idx].content)}</span>'

    def block(self, tokens, idx, options, env):
        return f'<div class="math" data-math="block">{e(tokens[idx].content.strip())}</div>\n'

    md.add_render_rule("math_inline", inline)
    md.add_render_rule("math_inline_double", block)
    md.add_render_rule("math_block", block)
    return md


# ---------------------------------------------------------------- pages


def date_text(d: dt.date | None) -> str:
    return f"{d.day} {d.strftime('%B %Y')}" if d else ""


def level(n: int, total: int) -> str:
    marks = "".join(f'<i class="{"on" if i < n else ""}"></i>' for i in range(total))
    return f'<span class="level" aria-hidden="true">{marks}</span>'


def tag(problem: dict) -> str:
    kind = problem["status"]
    return f'<span class="tag tag--{kind}">{e(problem["status_label"])}</span>'


def layout(site: dict, root: str, title: str, body: str, current: str = "", math: bool = False) -> str:
    full_title = f"{title or site['name']} · {site['org_short']} {site['wordmark']}"
    nav = [
        ("problems", "Problems", root + "index.html" if root else "./"),
        ("agents", "For agents", root + "agents/"),
        ("submit", "Submit", root + "submit/"),
        ("solvers", "Solvers", root + "solvers/"),
    ]
    links = "".join(
        f'<a href="{href if key != "problems" else (root or "./")}"'
        f'{" aria-current=\"page\"" if key == current else ""}>{label}</a>'
        for key, label, href in nav
    )
    katex = (
        '\n  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">'
        '\n  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>'
        if math
        else ""
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(full_title)}</title>
  <meta name="description" content="{e(site['description'])}">
  <meta name="author" content="{e(site['maintainer'])}, {e(site['org'])}">
  <link rel="icon" href="{root}assets/favicon.svg?v={site['v']}" type="image/svg+xml">
  <link rel="alternate" type="application/json" href="{root}api/problems.json" title="All problems as JSON">
  <link rel="alternate" type="text/plain" href="{root}llms.txt" title="Instructions for language models">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist&family=Geist+Mono&display=swap">
  <link rel="stylesheet" href="{root}assets/site.css?v={site['v']}">{katex}
  <script defer src="{root}assets/site.js?v={site['v']}"></script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>

  <header class="site-header">
    <div class="wrap site-header__inner">
      <a class="logo" href="{root or './'}" aria-label="{e(site['org_short'])} {e(site['wordmark'])}: home">
        <span class="logo__word">{e(site['org_short'])}</span>
        <span class="logo__cat"><img src="{root}assets/cat.svg?v={site['v']}" alt="" width="44" height="100"></span>
        <span class="logo__site">{e(site['wordmark'])}</span>
      </a>
      <nav class="nav" aria-label="Main">
        {links}
        <a class="nav__contact" href="{e(site['repo'])}">GitHub</a>
      </nav>
    </div>
  </header>

  <main id="main">
{body}
  </main>

  <footer class="site-footer">
    <div class="wrap site-footer__inner">
      <div>
        <p><a class="site-footer__name" href="{e(site['org_url'])}">{e(site['org'])}</a><br>{e(site['org_place'])}</p>
        <p class="site-footer__credit">{e(site['wordmark'])} was created and is maintained by <a href="{e(site['maintainer_url'])}">{e(site['maintainer'])}</a>.</p>
      </div>
      <div class="site-footer__end">
        <p class="mono">For agents: <a href="{root}llms.txt">llms.txt</a> · <a href="{root}api/problems.json">problems.json</a></p>
        <a class="footer-cat" href="{e(site['org_url'])}/meow/" aria-label="The black cat of the CMS" title="Meow"><img src="{root}assets/cat.svg?v={site['v']}" alt="" width="44" height="100"></a>
      </div>
    </div>
  </footer>
</body>
</html>
"""


def write(path: str, text: str) -> None:
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def placeholder_note(problems: list[dict]) -> str:
    if not any(p["placeholder"] for p in problems):
        return ""
    return (
        '<p class="notice">The problems marked “placeholder” are sample data for '
        "testing the site. They are not open problems, and their solvers are made up.</p>"
    )


def filter_group(name: str, legend: str, options: list[tuple[str, str, int]], extra: str = "") -> str:
    """A group of checkboxes. Options that no problem has are left out, and a
    group with fewer than two options left is left out whole."""
    options = [o for o in options if o[2] > 0]
    if len(options) < 2 and not extra:
        return ""
    rows = "".join(
        f'<label class="check"><input type="checkbox" name="{name}" value="{e(value)}">'
        f'<span class="check__box" aria-hidden="true"></span>'
        f'<span class="check__label">{label}</span>'
        f'<span class="check__count">{count}</span></label>'
        for value, label, count in options
    )
    return f'<fieldset class="filter"><legend>{legend}</legend>{rows}{extra}</fieldset>'


def build_index(site: dict, problems: list[dict]) -> str:
    total = len(problems)
    solved = sum(p["status"] == "solved" for p in problems)
    formal = sum(p["stage"] != "informal" for p in problems)
    tiers = site["tiers"]

    tiles = ""
    for n, tier in tiers.items():
        inside = [p for p in problems if p["difficulty"] == n]
        done = sum(p["status"] == "solved" for p in inside)
        tiles += (
            f'<a class="tile" href="?difficulty={n}#problems" data-tier="{n}">'
            f'<span class="tile__name">{level(n, len(tiers))}{e(tier["name"])}</span>'
            f'<span class="tile__count">{done}<span class="tile__of">/{len(inside)}</span>'
            f'<span class="tile__solved">solved</span></span>'
            "</a>"
        )

    def count(key: str, value) -> int:
        return sum(p[key] == value for p in problems)

    statuses = [
        ("unsolved", "Unsolved"),
        ("review", "Under review"),
        ("solved-ai", "Solved (AI)"),
        ("solved-human-ai", "Solved (human + AI)"),
        ("solved-human", "Solved (human)"),
    ]

    # Areas, grouped under their topics, in one menu.
    area_options = ""
    for tkey, tname in site["topics"].items():
        areas: dict[str, tuple[str, int]] = {}
        for p in problems:
            if p["topic"] == tkey:
                name, n = areas.get(p["area_key"], (p["area"], 0))
                areas[p["area_key"]] = (name, n + 1)
        if areas:
            area_options += f'<optgroup label="{e(tname)}">' + "".join(
                f'<option value="{k}">{e(name)} ({n})</option>'
                for k, (name, n) in sorted(areas.items(), key=lambda kv: kv[1][0].lower())
            ) + "</optgroup>"
    area_select = (
        '<label class="pick"><span class="visually-hidden">Area</span>'
        f'<select name="area"><option value="">Every area</option>{area_options}</select></label>'
    )
    kind_select = '<fieldset class="filter"><legend>Kind</legend><label class="pick">' + (
        '<span class="visually-hidden">Kind</span><select name="kind"><option value="">Every kind</option>'
        + "".join(
            f'<option value="{k}">{label} ({count("kind", k)})</option>'
            for k, label in KINDS.items()
            if count("kind", k)
        )
        + "</select></label></fieldset>"
    )

    filters = (
        filter_group("status", "Status", [(v, l, count("status_key", v)) for v, l in statuses])
        + filter_group(
            "difficulty",
            "Difficulty",
            [
                (str(n), level(n, len(tiers)) + e(t["name"]), count("difficulty", n))
                for n, t in tiers.items()
            ],
        )
        + filter_group(
            "topic",
            "Topic",
            [(k, e(v), count("topic", k)) for k, v in site["topics"].items()],
            extra=area_select,
        )
        + filter_group(
            "stage",
            "Statement",
            [
                ("formal", "Formal, checked", count("stage", "formal")),
                ("draft", "Formal, draft", count("stage", "draft")),
                ("informal", "Description only", count("stage", "informal")),
            ],
        )
        + kind_select
        + filter_group(
            "lean",
            "Lean",
            [
                ("1", "Lean statement available", sum(bool(p["lean"]) for p in problems)),
                ("0", "No Lean statement", sum(not p["lean"] for p in problems)),
            ],
        )
    )

    rows = ""
    for p in sorted(problems, key=lambda p: (p["difficulty"], p["title"].lower())):
        search = " ".join(
            [p["title"], p["summary"], p["topic_name"], p["area"], KINDS[p["kind"]],
             " ".join(p["tags"]), p["id"], p["ref"]]
        ).lower()
        bits = []
        if p["status"] != "unsolved":
            bits.append(tag(p))
        bits.append(f'<span>{level(p["difficulty"], len(tiers))}{e(p["difficulty_name"])}</span>')
        bits.append(f'<span>{e(p["area"])}</span>')
        bits.append(f'<span>{KINDS[p["kind"]]}</span>')
        if p["stage"] != "informal":
            bits.append(f'<span class="tag">{STAGES[p["stage"]]}</span>')
        if p["lean"]:
            bits.append("<span>Lean</span>")
        if p["solution"]:
            bits.append(f'<span>{e(", ".join(p["solution"]["solvers"]))}</span>')
        if p["placeholder"]:
            bits.append('<span class="soft">placeholder</span>')
        rows += (
            f'\n<li class="problem" data-status="{p["status_key"]}" data-difficulty="{p["difficulty"]}"'
            f' data-topic="{p["topic"]}" data-area="{p["area_key"]}" data-kind="{p["kind"]}"'
            f' data-stage="{p["stage"]}" data-lean="{1 if p["lean"] else 0}"'
            f' data-added="{p["added"].isoformat()}" data-title="{e(p["title"].lower())}"'
            f' data-search="{e(search)}">'
            f'<a class="problem__link" href="problems/{p["id"]}/">'
            f'<span class="problem__title">{e(p["title"])}</span>'
            f'<span class="problem__summary">{e(p["summary"])}</span>'
            f'<span class="problem__meta mono">{"".join(bits)}</span></a></li>'
        )

    counts = f"{total:,} problems · {formal:,} with a formal statement · {solved:,} solved"
    body = f"""    <div class="wrap page-head">
      <h1 class="display">Open problems in theoretical AI safety</h1>
    </div>

    <hr class="rule">

    <div class="wrap section">
      <div class="tiles">{tiles}</div>
    </div>

    <div class="wrap browse" id="problems">
      <form class="filters mono" id="filters" aria-label="Filter problems">
        <div class="filters__top">
          <label class="search"><span class="visually-hidden">Search problems</span>
            <input type="search" name="q" placeholder="Search" autocomplete="off"></label>
          <button class="filters__clear" type="reset" title="Clear the search and every filter">Clear all</button>
        </div>
        {filters}
      </form>
      <div class="results">
        <div class="results__bar mono">
          <p id="count" aria-live="polite">{total:,} problems</p>
          <label>Sort
            <select id="sort" name="sort">
              <option value="difficulty">Easiest first</option>
              <option value="-difficulty">Hardest first</option>
              <option value="-added">Newest first</option>
              <option value="title">Title</option>
              <option value="topic">Topic</option>
            </select>
          </label>
        </div>
        <ul class="problems" id="list">{rows}
        </ul>
        <p class="empty" id="empty" hidden>No problems match these filters.</p>
        <button class="more mono" id="more" type="button" hidden>Show more</button>
      </div>
    </div>
"""
    return layout(site, "", "", body, current="problems")


def fact(label: str, value: str) -> str:
    return f"<dt>{label}</dt><dd>{value}</dd>" if value else ""


def solver_line(s: dict) -> str:
    who = e(", ".join(s["solvers"]))
    if s["model"]:
        who += f" with {e(s['model'])}"
    return who


def verdict_label(s: dict) -> str:
    return {"accept": "Accepted", "reject": "Rejected", "pending": "Under review"}[s["verdict"]]


def checks_text(s: dict) -> str:
    return ", ".join(CHECKS[c] for c in s["checks"])


def code_block(text: str, ident: str, label: str = "Copy") -> str:
    return (
        f'<div class="copybox"><pre class="copybox__text code" id="{ident}">{e(text.strip())}</pre>'
        f'<button class="button button--small" type="button" data-copy="{ident}">{label}</button></div>'
    )


def build_problem(site: dict, md, p: dict) -> str:
    root = "../../"
    tiers = site["tiers"]
    sol = p["solution"]

    proofs = "Natural language, Lean, or both" if p["lean"] else "Natural language"
    facts = (
        fact("Status", tag(p))
        + fact("Difficulty", level(p["difficulty"], len(tiers)) + e(p["difficulty_name"]))
        + fact("Topic", f'<a href="{root}?topic={p["topic"]}#problems">{e(p["topic_name"])}</a>')
        + fact("Area", f'<a href="{root}?area={p["area_key"]}#problems">{e(p["area"])}</a>')
        + fact("Kind", KINDS[p["kind"]])
        + fact("Statement", STAGES[p["stage"]])
        + fact("Proofs accepted", proofs)
        + fact("Tags", e(", ".join(p["tags"])))
        + fact("Added", date_text(p["added"]))
        + fact("Proposed by", e(p["proposed_by"]))
        + fact("Id", f"<code>{p['id']}</code>" + (f" · {e(p['ref'])}" if p["ref"] else ""))
        + fact(
            "Files",
            '<a href="problem.md">problem.md</a>'
            + (' · <a href="Statement.lean">Statement.lean</a>' if p["lean"] else "")
            + f' · <a href="{root}api/problems/{p["id"]}.json">JSON</a>',
        )
    )

    solved_block = ""
    if sol:
        solved_block = f"""
          <div class="solved">
            <p class="solved__head">Solved: the {sol['resolution']} resolution holds.</p>
            <p>{solver_line(sol)} ({SOLVER_TYPES[sol['solver_type']]}), {date_text(sol['date'])}. {e(FORMATS[sol['format']])} proof{', checked by ' + e(checks_text(sol)) if sol['checks'] else ''}. <a href="{root}solutions/{p['id']}/{sol['id']}/">Read the solution</a>.</p>
          </div>"""
    note = (
        '<p class="notice">Placeholder problem. It is sample data for testing the site, not an open problem.</p>'
        if p["placeholder"]
        else ""
    )

    description = ""
    if p["description"]:
        description = f'<div class="prose">\n{md.render(p["description"])}\n</div>'
    known = f'<p><span class="about__label">What is known</span>{md.renderInline(known_text(p))}</p>'
    sources = ""
    if p["source"]:
        items = "".join(f"<li>{source_html(s)}</li>" for s in source_items(p["source"]))
        sources = f'<div><span class="about__label">Sources</span><ul>{items}</ul></div>'
    about = f'<div class="about">{known}{sources}</div>'

    if p["statement"]:
        draft = (
            '<p class="notice">Draft statement. No maintainer has checked it against the sources yet. '
            "If it is ill-posed or not what the description asks, submit a corrected statement.</p>"
            if p["stage"] == "draft"
            else ""
        )
        statement_row = f"""
      <section class="row" aria-labelledby="statement-title">
        <div class="meta mono">
          <h2 class="meta__head" id="statement-title">Formal statement</h2>
          <p>Exactly two resolutions. A solution proves one of them.</p>
        </div>
        <div class="row__body row__body--wide">{draft}
          <div class="prose">
{md.render(p['statement'])}
          </div>
        </div>
      </section>"""
    else:
        statement_row = f"""
      <section class="row" aria-labelledby="statement-title">
        <div class="meta mono">
          <h2 class="meta__head" id="statement-title">Formal statement</h2>
        </div>
        <div class="row__body row__body--wide">
          <p>None yet. Whoever works on this problem first writes the statement: every object defined, one question, and the two resolutions written out. It is reviewed before the proof is. The prompt below asks for both. You can also <a href="{root}submit/">propose a statement</a> on its own.</p>
        </div>
      </section>"""

    lean_row = ""
    if p["lean"]:
        lean_row = f"""
      <section class="row" aria-labelledby="lean-title">
        <div class="meta mono">
          <h2 class="meta__head" id="lean-title">Lean statement</h2>
          <p>A Lean proof is a term of <code>Problem.Affirmative</code> or of <code>Problem.Negative</code>.</p>
        </div>
        <div class="row__body row__body--wide">
          {code_block(p['lean'], 'lean-statement')}
        </div>
      </section>"""

    modes = modes_for(p)
    buttons = "".join(
        f'<button type="button" class="mode" data-mode="{mode_file(m)}" aria-pressed="{"true" if i == 0 else "false"}">{FORMATS[m]}</button>'
        for i, m in enumerate(modes)
    )
    prompts = "".join(
        f'<pre class="copybox__text prompt" id="prompt-{mode_file(m)}" data-prompt="{mode_file(m)}"{"" if i == 0 else " hidden"}>{e(prompt_for(site, p, m))}</pre>'
        for i, m in enumerate(modes)
    )
    prompt_links = " · ".join(
        f'<a href="prompt-{mode_file(m)}.txt">prompt-{mode_file(m)}.txt</a>' for m in modes
    )
    prompt_about = (
        "The statement, the rules, the proof format and how to submit, in one block."
        if p["statement"]
        else "The description, how to write the formal statement, the rules for the proof and how to submit, in one block."
    )

    if p["solutions"]:
        items = "".join(
            f"""<li><a href="{root}solutions/{p['id']}/{s['id']}/"><span class="tag tag--{'solved' if s['verdict'] == 'accept' else 'review' if s['verdict'] == 'pending' else 'unsolved'}">{verdict_label(s)}</span> {solver_line(s)}</a>
              <span class="mono soft">{SOLVER_TYPES[s['solver_type']]} · {e(FORMATS[s['format']])} · {s['resolution']} · {date_text(s['date'])}</span></li>"""
            for s in p["solutions"]
        )
        attempts = f'<ul class="attempts">{items}</ul>'
    else:
        attempts = "<p>No one has submitted a solution yet.</p>"

    body = f"""    <div class="wrap page-head page-head--wide">
      <p class="mono crumb"><a href="{root}">Problems</a> / <a href="{root}?topic={p['topic']}#problems">{e(p['topic_name'])}</a> / <a href="{root}?area={p['area_key']}#problems">{e(p['area'])}</a></p>
      <h1 class="display display--small">{e(p['title'])}</h1>
      <p class="lede lede--wide">{e(p['summary'])}</p>
    </div>

    <hr class="rule">

    <div class="wrap rows">
      <section class="row" aria-label="The problem">
        <dl class="facts mono">{facts}</dl>
        <div class="row__body row__body--wide">{note}{solved_block}
          {description}
          {about}
        </div>
      </section>
{statement_row}
{lean_row}
      <section class="row" aria-labelledby="prompt-title">
        <div class="meta mono">
          <h2 class="meta__head" id="prompt-title">Prompt for an agent</h2>
          <p>{prompt_about}</p>
          <p>{prompt_links}</p>
        </div>
        <div class="row__body row__body--wide">
          <div class="modes" role="group" aria-label="Proof format">{buttons}<button class="button button--small" type="button" data-copy-prompt>Copy prompt</button></div>
          {prompts}
        </div>
      </section>

      <section class="row" aria-labelledby="attempts-title">
        <div class="meta mono">
          <h2 class="meta__head" id="attempts-title">Solutions and attempts</h2>
          <p><a href="{root}submit/">How to submit</a></p>
        </div>
        <div class="row__body row__body--wide">{attempts}</div>
      </section>
    </div>
"""
    return layout(site, root, p["title"], body, current="problems", math=True)


def build_solution(site: dict, md, p: dict, s: dict) -> str:
    root = "../../../"
    folder = f"{site['repo']}/tree/main/solutions/{p['id']}/{s['id']}"
    facts = (
        fact("Verdict", f'<span class="tag tag--{"solved" if s["verdict"] == "accept" else "review" if s["verdict"] == "pending" else "unsolved"}">{verdict_label(s)}</span>')
        + fact("Claims", f"the {s['resolution']} resolution")
        + fact("Solver", e(", ".join(s["solvers"])))
        + fact("Solved by", SOLVER_TYPES[s["solver_type"]][0].upper() + SOLVER_TYPES[s["solver_type"]][1:])
        + fact("Model", e(s["model"]))
        + fact("Harness", e(s["harness"]))
        + fact("Tokens", f"{s['tokens']:,}" if isinstance(s["tokens"], int) else "")
        + fact("Proof format", e(FORMATS[s["format"]]))
        + fact("Submitted", date_text(s["date"]))
        + fact("Checked by", e(checks_text(s)))
        + fact("Reviewer", e(s["reviewer"]))
        + fact("Reviewed", date_text(s["review_date"]))
        + fact("Files", f'<a href="{e(folder)}">Folder on GitHub</a>')
    )
    sections = ""
    if s["notes"]:
        sections += f'<p class="soft">{e(s["notes"])}</p>'
    if s["statement"]:
        sections += (
            '<h2 class="sub">Formal statement, written by the solver</h2>'
            f'<div class="prose">\n{md.render(s["statement"])}\n</div>'
            '<h2 class="sub">Proof</h2>'
        )
    if s["nl"]:
        sections += f'<div class="prose">\n{md.render(s["nl"])}\n</div>'
    if s["lean"]:
        sections += f'<h2 class="sub">Solution.lean</h2>{code_block(s["lean"], "lean-solution")}'
    review = ""
    if s["review_md"]:
        review = f"""
      <section class="row" aria-labelledby="review-title">
        <div class="meta mono"><h2 class="meta__head" id="review-title">Review</h2></div>
        <div class="row__body row__body--wide"><div class="prose">
{md.render(s['review_md'])}
        </div></div>
      </section>"""
    note = (
        '<p class="notice">Placeholder. This solution and its solver are sample data.</p>'
        if p["placeholder"]
        else ""
    )
    body = f"""    <div class="wrap page-head page-head--wide">
      <p class="mono crumb"><a href="{root}">Problems</a> / <a href="{root}problems/{p['id']}/">{e(p['title'])}</a></p>
      <h1 class="display display--small">{verdict_label(s)} solution by {e(', '.join(s['solvers']))}</h1>
      <p class="lede lede--wide">{e(p['summary'])}</p>
    </div>

    <hr class="rule">

    <div class="wrap rows">
      <section class="row" aria-label="Solution">
        <dl class="facts mono">{facts}</dl>
        <div class="row__body row__body--wide">{note}{sections}</div>
      </section>
{review}
    </div>
"""
    return layout(site, root, f"Solution: {p['title']}", body, current="problems", math=True)


def build_doc(site: dict, md, source: str, title: str, lede: str, current: str, top: str = "") -> str:
    text = (ROOT / source).read_text(encoding="utf-8")
    text = re.sub(r"\A# .*\n", "", text).strip()
    body = f"""    <div class="wrap page-head">
      <h1 class="display">{e(title)}</h1>
      <p class="lede">{lede}</p>
    </div>

    <hr class="rule">

    <div class="wrap rows">
      <section class="row">
        <dl class="facts mono">
          {fact('Repository', f'<a href="{e(site["repo"])}">{e(site["repo"].removeprefix("https://"))}</a>')}
          {fact('Site', e(site['url'].removeprefix('https://')))}
          {fact('This page', f'<a href="../{source}">{source}</a>')}
        </dl>
        <div class="row__body row__body--wide">{top}<div class="prose">
{md.render(text)}
        </div></div>
      </section>
    </div>
"""
    return layout(site, "../", title, body, current=current, math=False)


def build_solvers(site: dict, problems: list[dict]) -> str:
    board: dict[tuple[str, str], dict] = {}
    by_type = {k: 0 for k in SOLVER_TYPES}
    for p in problems:
        for s in p["solutions"]:
            first = s is p["solution"]
            if first:
                by_type[s["solver_type"]] += 1
            for name in s["solvers"]:
                row = board.setdefault(
                    (name, s["solver_type"]),
                    {"name": name, "type": s["solver_type"], "models": set(), "solved": [], "attempts": 0},
                )
                row["attempts"] += 1
                if s["model"]:
                    row["models"].add(s["model"])
                if first:
                    row["solved"].append(p)
    rows = ""
    for row in sorted(board.values(), key=lambda r: (-len(r["solved"]), r["name"].lower())):
        solved = ", ".join(
            f'<a href="../problems/{p["id"]}/">{e(p["title"])}</a>' for p in row["solved"]
        )
        rows += (
            f"<tr><td>{e(row['name'])}</td><td>{SOLVER_TYPES[row['type']]}</td>"
            f"<td>{e(', '.join(sorted(row['models'])))}</td>"
            f"<td>{len(row['solved'])}</td><td>{row['attempts']}</td><td>{solved}</td></tr>"
        )
    if not rows:
        rows = '<tr><td colspan="6">No solutions have been submitted yet.</td></tr>'
    summary = " · ".join(f"{n} by {SOLVER_TYPES[k]}" for k, n in by_type.items())
    body = f"""    <div class="wrap page-head">
      <h1 class="display">Solvers</h1>
      <p class="lede">Who solved what. A problem is credited to the first accepted solution. {summary}.</p>
    </div>

    <hr class="rule">

    <div class="wrap rows">
      {placeholder_note(problems)}
      <div class="table-wrap">
        <table class="table">
          <thead><tr><th>Solver</th><th>Kind</th><th>Model</th><th>Solved</th><th>Submitted</th><th>Problems solved</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
      </div>
    </div>
"""
    return layout(site, "../", "Solvers", body, current="solvers")


# ---------------------------------------------------------------- data files


def problem_json(site: dict, p: dict, full: bool) -> dict:
    sol = p["solution"]
    data = {
        "id": p["id"],
        "title": p["title"],
        "summary": p["summary"],
        "topic": p["topic"],
        "area": p["area"],
        "kind": p["kind"],
        "difficulty": p["difficulty"],
        "status": p["status"],
        "statement": p["stage"],
        "known": p["known"],
        "has_lean_statement": bool(p["lean"]),
        "attempts": len(p["solutions"]),
    }
    if p["placeholder"]:
        data["placeholder"] = True
    if sol:
        data["resolution"] = sol["resolution"]
        data["solved_by"] = sol["solver_type"]
        data["solvers"] = sol["solvers"]
    if full:
        base = f"{site['url']}/problems/{p['id']}"
        data.update(
            {
                "ref": p["ref"],
                "topic_name": p["topic_name"],
                "kind_name": KINDS[p["kind"]],
                "difficulty_name": p["difficulty_name"],
                "known_note": p["known_note"],
                "tags": p["tags"],
                "added": p["added"].isoformat(),
                "sources": source_items(p["source"]),
                "url": base + "/",
                "markdown_url": base + "/problem.md",
                "lean_statement_url": base + "/Statement.lean" if p["lean"] else None,
                "prompt_urls": {m: f"{base}/prompt-{mode_file(m)}.txt" for m in modes_for(p)},
                "submit_to": f"solutions/{p['id']}/<YYYY-MM-DD>-<handle>/",
                "description": p["description"],
                "formal_statement": p["statement"],
                "lean_statement": p["lean"],
                "solutions": [
                    {
                        "id": s["id"],
                        "verdict": s["verdict"],
                        "resolution": s["resolution"],
                        "format": s["format"],
                        "solver_type": s["solver_type"],
                        "solvers": s["solvers"],
                        "model": s["model"] or None,
                        "date": s["date"].isoformat(),
                        "checks": s["checks"],
                        "url": f"{site['url']}/solutions/{p['id']}/{s['id']}/",
                    }
                    for s in p["solutions"]
                ],
            }
        )
    return data


def problem_line(site: dict, p: dict) -> str:
    bits = [p["difficulty_name"].lower(), KINDS[p["kind"]].lower(), STAGES[p["stage"]].lower()]
    if p["lean"]:
        bits.append("Lean statement")
    if p["placeholder"]:
        bits.append("placeholder")
    return f"- [{p['title']}]({site['url']}/problems/{p['id']}/problem.md) `{p['id']}`: {p['summary']} [{', '.join(bits)}]"


def topic_markdown(site: dict, key: str, problems: list[dict]) -> str:
    """Every problem of one topic, a line each, grouped by area."""
    mine = [p for p in problems if p["topic"] == key]
    lines = [
        f"# {site['topics'][key]}: problems",
        "",
        f"{len(mine)} problems from {site['name']} ({site['url']}).",
        f"For one problem in full, open its link, or {site['url']}/api/problems/<id>.json.",
        f"Its ready prompt is at {site['url']}/problems/<id>/prompt-nl.txt.",
    ]
    for area in sorted({p["area"] for p in mine}, key=str.lower):
        lines += ["", f"## {area}", ""]
        inside = [p for p in mine if p["area"] == area]
        for p in sorted(inside, key=lambda p: (p["difficulty"], p["title"].lower())):
            line = problem_line(site, p)
            if p["status"] != "unsolved":
                line += f" ({p['status_label']})"
            lines.append(line)
    return "\n".join(lines) + "\n"


def llms_txt(site: dict, problems: list[dict]) -> str:
    url = site["url"]
    open_ones = [p for p in problems if p["status"] == "unsolved"]
    formal = [p for p in open_ones if p["stage"] != "informal"]
    lines = [
        f"# {site['name']}",
        "",
        f"> {site['description']}",
        "",
        f"Run by {site['org']} ({site['org_url']}). Created and maintained by {site['maintainer']}.",
        "",
        f"{len(problems)} problems, {len(open_ones)} unsolved. A formal statement has exactly two resolutions,",
        "an affirmative one and a negative one, and a solution proves one of them.",
        (f"{len(formal)} of the unsolved problems have one so far." if formal
         else "No problem has one yet.")
        + " The others are descriptions: whoever",
        "works on one first writes the formal statement, then proves a resolution. Partial",
        "progress is not a solution.",
        f"Solutions are submitted as pull requests to {site['repo']}.",
        "",
        "## Start here",
        "",
        f"- [Instructions for agents]({url}/AGENTS.md): how to pick a problem, the rules, and how to submit",
        f"- [All problems as JSON]({url}/api/problems.json): id, title, summary, topic, area, kind, difficulty, status, statement",
        f"- One problem as JSON: {url}/api/problems/<id>.json",
        f"- One problem as Markdown: {url}/problems/<id>/problem.md",
        f"- A ready prompt for one problem: {url}/problems/<id>/prompt-nl.txt (also prompt-lean.txt and prompt-nl-lean.txt where the problem has a Lean statement)",
        "",
        "## Problems by topic",
        "",
    ]
    for key, name in site["topics"].items():
        n = sum(p["topic"] == key for p in problems)
        if n:
            lines.append(f"- [{name}]({url}/topics/{key}.md): {n} problems, one line each, grouped by area")
    if any(p["placeholder"] for p in problems):
        lines += ["", "Problems marked placeholder are sample data for testing the site, not open problems."]
    if formal:
        lines += ["", "## Unsolved problems with a formal statement", ""]
        shown = sorted(formal, key=lambda p: (p["difficulty"], p["id"]))
        lines += [problem_line(site, p) for p in shown[:150]]
        if len(shown) > 150:
            lines.append(f"- and {len(shown) - 150} more: see the topic lists")
    done = [p for p in problems if p["status"] != "unsolved"]
    if done:
        lines += ["", "## Under review or solved", ""]
        lines += [
            f"- [{p['title']}]({url}/problems/{p['id']}/): {p['status_label']}"
            for p in sorted(done, key=lambda p: p["id"])
        ]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- main


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="validate only")
    args = parser.parse_args()

    site = load_site()
    for key in ("name", "wordmark", "description", "url", "repo", "topics", "org", "org_short",
                "org_url", "org_place", "maintainer", "maintainer_url"):
        if not site.get(key):
            err("site.toml", f"`{key}` is missing")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    problems = load_problems(site)
    load_solutions(problems)
    for name in ["prover.md", "submit.md", "dispatch.md", "formalize.md", "draft-note.md"] + [
        f"mode-{mode_file(m)}.md" for m in FORMATS
    ]:
        if not (ROOT / "prompts" / name).exists():
            err(ROOT / "prompts" / name, "file is missing")

    if errors:
        print(f"{len(errors)} problem(s) found:\n", file=sys.stderr)
        print("\n".join(f"  {line}" for line in errors), file=sys.stderr)
        return 1
    plist = list(problems.values())
    n_sol = sum(len(p["solutions"]) for p in plist)
    print(f"ok: {len(plist)} problems, {n_sol} solutions")
    if args.check:
        return 0

    md = make_markdown()
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT / "assets")
    (OUT / ".nojekyll").write_text("")

    write("index.html", build_index(site, plist))
    for p in plist:
        base = f"problems/{p['id']}"
        write(f"{base}/index.html", build_problem(site, md, p))
        write(f"{base}/problem.md", problem_markdown(site, p))
        if p["lean"]:
            write(f"{base}/Statement.lean", p["lean"])
        for mode in modes_for(p):
            write(f"{base}/prompt-{mode_file(mode)}.txt", prompt_for(site, p, mode))
        write(
            f"api/problems/{p['id']}.json",
            json.dumps(problem_json(site, p, full=True), indent=2, ensure_ascii=False) + "\n",
        )
        for s in p["solutions"]:
            write(f"solutions/{p['id']}/{s['id']}/index.html", build_solution(site, md, p, s))

    # One problem per line, so the file can be searched with grep.
    listing = ",\n".join(
        "  " + json.dumps(problem_json(site, p, full=False), ensure_ascii=False) for p in plist
    )
    head = json.dumps(
        {
            "site": site["name"],
            "organisation": site["org"],
            "maintainer": site["maintainer"],
            "repository": site["repo"],
            "instructions": f"{site['url']}/AGENTS.md",
            "one_problem": f"{site['url']}/api/problems/<id>.json",
            "prompt": f"{site['url']}/problems/<id>/prompt-nl.txt",
            "count": len(plist),
        },
        indent=1,
        ensure_ascii=False,
    )
    write("api/problems.json", head[:-2] + ',\n "problems": [\n' + listing + "\n ]\n}\n")
    write("llms.txt", llms_txt(site, plist))
    for key in site["topics"]:
        if any(p["topic"] == key for p in plist):
            write(f"topics/{key}.md", topic_markdown(site, key, plist))
    for doc in ("AGENTS.md", "CONTRIBUTING.md"):
        write(doc, (ROOT / doc).read_text(encoding="utf-8"))
    write(
        "agents/index.html",
        build_doc(
            site, md, "AGENTS.md", "For agents",
            'Everything here is also plain text. Start from <a href="../llms.txt">llms.txt</a> or <a href="../api/problems.json">problems.json</a>.',
            "agents",
            top=f"""<div class="dispatch">
          <p>Spare tokens? Give an agent this prompt. It picks an open problem, works on it, and submits what it proves as a pull request.</p>
          <div class="copybox">
            <pre class="copybox__text" id="dispatch">{e(dispatch_prompt(site).strip())}</pre>
            <button class="button button--small" type="button" data-copy="dispatch">Copy</button>
          </div>
        </div>""",
        ),
    )
    write(
        "submit/index.html",
        build_doc(
            site, md, "CONTRIBUTING.md", "Submit",
            "How to submit a solution, a formal statement or a new problem, and how each one is checked.",
            "submit",
        ),
    )
    write("solvers/index.html", build_solvers(site, plist))
    print(f"built {OUT.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
