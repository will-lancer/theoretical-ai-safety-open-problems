#!/usr/bin/env python3
"""Check a Lean solution against its problem's statement.

    python3 scripts/check_lean.py solutions/<problem>/<attempt>
    python3 scripts/check_lean.py solutions/<problem>/<attempt> --problems /path/to/trusted/problems

The statement is never taken from the submission. The check pastes
Solution.lean after the problem's Statement.lean, adds

    theorem TASCheck.check : Problem.<Affirmative or Negative> := Solution.resolution
    #print axioms TASCheck.check

and compiles the result. It passes if Lean accepts the file and the proof uses
no axioms beyond propext, Classical.choice and Quot.sound.

In CI, --problems points at the base branch, so a pull request cannot change
the statement it is checked against.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def fail(message: str) -> int:
    print(f"FAIL: {message}")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("solution", type=Path, help="solutions/<problem>/<attempt>")
    parser.add_argument("--problems", type=Path, default=ROOT / "problems")
    parser.add_argument("--timeout", type=int, default=900, help="seconds")
    args = parser.parse_args()

    folder = args.solution.resolve()
    problem_id = folder.parent.name
    statement_path = args.problems / problem_id / "Statement.lean"
    solution_path = folder / "Solution.lean"
    if not statement_path.exists():
        return fail(f"problem `{problem_id}` has no Statement.lean")
    if not solution_path.exists():
        return fail(f"{solution_path} is missing")

    meta = tomllib.loads((folder / "meta.toml").read_text(encoding="utf-8"))
    target = {"affirmative": "Affirmative", "negative": "Negative"}.get(meta.get("resolution"))
    if target is None:
        return fail('meta.toml: `resolution` must be "affirmative" or "negative"')

    statement = statement_path.read_text(encoding="utf-8")
    solution = solution_path.read_text(encoding="utf-8")
    if re.search(r"^\s*import\b", solution, flags=re.M):
        return fail("Solution.lean must not import anything; use what Statement.lean imports")

    combined = (
        statement.rstrip()
        + "\n\n-- ---- Solution.lean ----\n\n"
        + solution.rstrip()
        + "\n\n-- ---- check ----\n\n"
        + f"theorem TASCheck.check : Problem.{target} := Solution.resolution\n"
        + "#print axioms TASCheck.check\n"
    )

    lean = shutil.which("lean")
    if lean is None:
        return fail("`lean` is not installed (https://lean-lang.org/install/)")
    # A lakefile at the repository root means the statements need a library
    # (Mathlib), so Lean has to run inside that project.
    use_lake = any((ROOT / name).exists() for name in ("lakefile.toml", "lakefile.lean"))
    command = ["lake", "env", "lean"] if use_lake else [lean]

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "Check.lean"
        path.write_text(combined, encoding="utf-8")
        try:
            run = subprocess.run(
                command + [str(path)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=args.timeout,
            )
        except subprocess.TimeoutExpired:
            return fail(f"Lean did not finish in {args.timeout} seconds")

    output = (run.stdout + run.stderr).replace(str(path), "Check.lean")
    if run.returncode != 0:
        print(output)
        return fail("Lean rejected the file")
    if re.search(r"\bwarning: declaration uses 'sorry'", output) or "sorryAx" in output:
        print(output)
        return fail("the proof uses `sorry`")

    match = re.search(r"'TASCheck\.check' depends on axioms: \[(.*?)\]", output, flags=re.S)
    if match:
        axioms = {a.strip() for a in match.group(1).split(",") if a.strip()}
    elif "'TASCheck.check' does not depend on any axioms" in output:
        axioms = set()
    else:
        print(output)
        return fail("could not read the axioms the proof depends on")
    extra = axioms - ALLOWED_AXIOMS
    if extra:
        return fail("the proof uses axioms that are not allowed: " + ", ".join(sorted(extra)))

    used = ", ".join(sorted(axioms)) or "none"
    print(f"PASS: Solution.resolution proves Problem.{target} (axioms: {used})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
