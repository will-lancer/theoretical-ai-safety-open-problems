## Proof format: Lean 4

The Lean statement above defines `Problem.Affirmative` and `Problem.Negative`.
Your proof is a Lean 4 file, `Solution.lean`, that contains

    theorem Solution.resolution : Problem.Affirmative

or the same with `Problem.Negative`. It is checked by pasting it after the
Lean statement and compiling the result. So:

- no `import` lines: use only what the statement imports;
- no `sorry` and no new axioms (`propext`, `Classical.choice` and `Quot.sound`
  are allowed);
- do not redefine or shadow anything the statement defines.

In your final answer, THEOREM is the Lean proposition you proved and PROOF is
the full contents of `Solution.lean`.
