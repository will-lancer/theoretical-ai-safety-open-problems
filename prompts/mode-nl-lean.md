## Proof format: natural language and Lean 4

Give both proofs, of the same resolution.

1. A natural-language proof in the final-answer form above. Use Markdown, with
   LaTeX math between `$...$` and `$$...$$`. This text is your `solution.md`.
2. A Lean 4 file, `Solution.lean`. The Lean statement above defines
   `Problem.Affirmative` and `Problem.Negative`, and your file contains

       theorem Solution.resolution : Problem.Affirmative

   or the same with `Problem.Negative`. It is checked by pasting it after the
   Lean statement and compiling the result. So: no `import` lines, no `sorry`,
   no new axioms (`propext`, `Classical.choice` and `Quot.sound` are allowed),
   and nothing that redefines or shadows the statement's definitions.
