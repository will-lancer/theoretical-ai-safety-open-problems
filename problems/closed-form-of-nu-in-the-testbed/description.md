For a realizable analytic model, the expected training error is $\mathbb{E}[T_n]=(\lambda-2\nu)/n+o(1/n)$, where $\lambda$ is the learning coefficient and $\nu$ is the singular fluctuation. Watanabe writes $2\nu=\lim_n n\,\mathbb{E}[V_n]$, with $V_n$ the functional variance. In the regular case $\nu=\lambda=d/2$ with $d$ the number of parameters.

For reduced-rank regression and deep linear networks, $\lambda$ is known exactly. The task is the exact $\nu$ for reduced-rank regression of all ranks and for deep linear networks.

A recent paper interprets $\nu$ as a specific heat, the second derivative of the free energy in temperature. That is an interpretation and not a closed form for any architecture.
