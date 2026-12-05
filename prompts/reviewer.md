Below are a problem and a claimed solution. The problem has exactly two
resolutions, and the solver claims to have proved one of them.

Solvers on problems like this usually prove something other than what was
asked and present it as a solution. Assume that happened here. Find where.

Check in this order.

1. **Statement.** Does the THEOREM imply the claimed resolution exactly as the
   problem writes it? Compare the quantifiers, the hypotheses, the definitions
   and the domain. Look for:
   - a hypothesis the problem does not have;
   - "generic", "typical" or "almost every" where the problem says "every";
   - a bound where the problem asks for an equality;
   - a definition that differs from the problem's;
   - constants or error terms large enough to swallow the claim;
   - a fixed scale where the problem asks for a limit.
2. **Proof.** Go line by line and find the first step that does not follow.
   For every cited result, check that it is stated correctly and that its
   hypotheses hold here.
3. **Triviality.** Is the theorem true by definition, or a known result
   restated, so that it resolves nothing?

Output:

    VERDICT: REJECT or ACCEPT
    OBJECTIONS: numbered. For each one, quote the line, say what is wrong,
                and say what would fix it.

ACCEPT only if you tried to break the statement and the proof and failed. If
you cannot tell whether a step holds, REJECT and say what is missing.
