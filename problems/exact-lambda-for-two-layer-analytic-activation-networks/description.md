Consider the model $Y=A\sigma(BX)+N$ with activation $\sigma=\tanh$ and noise $N$. The input $X$ has dimension $N\ge 2$, the matrix $B\in\mathbb{R}^{H\times N}$ is the first layer, $A\in\mathbb{R}^{M\times H}$ is the second layer, and $H$ is the number of hidden units. The truth is realizable by a network with $H^*<H$ hidden units in general position.

The learning coefficient $\lambda$ is the largest pole of $\zeta(z)=\int K(w)^z\varphi(w)\,dw$ taken up to sign, where $K$ is the expected log-likelihood ratio to the true parameter. The multiplicity $m$ is the order of that pole. The task is to give the exact pair $(\lambda,m)$ as a function of $(N,M,H,H^*)$.

Exact values are known in special cases, including $N=1$. Kurumadani gives an upper bound for general non-polynomial analytic $\sigma$. That bound can be strict, and it is not tight for reduced-rank regression. Any answer must reproduce the $N=1$ value and satisfy $\lambda\le d/2$, where $d$ is the number of parameters.
