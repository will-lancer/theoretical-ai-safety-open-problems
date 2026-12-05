The learning coefficient $\lambda$ is minus the largest pole of $\zeta(z)=\int K(w)^z\varphi(w)\,dw$, where $K$ is the expected log-likelihood ratio to the truth. A slogan says that a simpler truth is a more degenerate singularity and so has a smaller $\lambda$.

Here is a precise version. Fix a two-layer tanh network with input dimension $N$, output dimension $M$ and $H$ hidden units. Let $q_1$ and $q_2$ be truths realizable with $H_1^*$ and $H_2^*$ hidden units respectively, in general position, with $H_1^*<H_2^*$. The task is to prove $\lambda(q_1)\le\lambda(q_2)$, or to give a counterexample.

Proving it only for $N=1$ does not count, nor does proving it only for reduced-rank regression, where it follows from the exact formula. In reduced-rank regression $\lambda$ increases with the true rank, which should be checked against the Aoyagi–Watanabe formula first.
