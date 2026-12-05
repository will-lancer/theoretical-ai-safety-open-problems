The singular fluctuation $\nu$ enters the expected training error $(\lambda-2\nu)/n+o(1/n)$, where $\lambda$ is the learning coefficient. It can be estimated from posterior samples drawn with stochastic gradient Langevin dynamics (SGLD).

The task has two parts. Once the exact value of $\nu$ is known for some models, such as reduced-rank regression and deep linear networks, measure the bias of SGLD-based estimates of $\nu$ across them. Also prove consistency of the estimator for normal crossing loss $K(w)=\prod_j w_j^{2k_j}$.
