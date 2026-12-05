Consider two local minima of the loss. One has a loss gap $\delta L$ and the two have a gap $\delta\lambda$ in their local learning coefficients (the RLCT of the loss near each minimum). As the sample size $n$ grows, the posterior moves from one minimum to the other.

The task is to give the crossing point $n^*$, including the $\log\log n$ and $O(1)$ corrections. It also asks for a bound on the posterior mass of the wrong phase at $n = n^*(1\pm\epsilon)$.

Known: Watanabe's formula $F_n(\beta) = \min_k\{nL(w_k) + (\lambda_k/\beta)\log n\} + O(\log\log n)$ for the free energy at inverse temperature $\beta$, where the minimum runs over the local minima $w_k$. The reinforcement-learning paper gives $n^*/\log n^* = \delta\lambda/\delta G$ to leading order, where $\delta G$ is the corresponding generalization-error gap.

The corrections need non-asymptotic free-energy bounds with explicit constants.
