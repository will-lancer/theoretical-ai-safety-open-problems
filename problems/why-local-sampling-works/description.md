The local learning coefficient $\lambda(w^*)$ at a local minimum $w^*$ is estimated by sampling from a localized tempered posterior, proportional to $\exp(-n\beta L_n(w)-\tfrac{\gamma}{2}\lVert w-w^*\rVert^2)$, using Langevin dynamics started at $w^*$. Here $\beta$ is an inverse temperature and $\gamma$ the strength of the localizing term.

The task is to find conditions on $(n\beta,\gamma,T)$, where $T$ is the run time, under which the estimator recovers $\lambda(w^*)$ and not the learning coefficient of a nearby, more degenerate point. Rates should be given.

Hitchcock and Hoogland report that stochastic gradient MCMC extracts non-trivial local information, a phenomenon they note lacks a theoretical explanation. Murfet calls the question of why SGLD works so well, even in deep linear networks, a good open problem.
