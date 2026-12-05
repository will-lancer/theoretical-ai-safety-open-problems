The local learning coefficient estimator is $\hat\lambda(w^*)=n\beta\big(\mathbb{E}^{\beta,\gamma}_w[L_n(w)]-L_n(w^*)\big)$. The expectation is under the localized tempered posterior proportional to $\exp(-n\beta L_n(w)-\tfrac{\gamma}{2}\lVert w-w^*\rVert^2)$, with the standard choice $\beta=1/\log n$. In practice it is computed with stochastic gradient Langevin dynamics (SGLD).

Constant-step SGLD does not converge to the Langevin limit even for strongly convex objectives (Brosse et al. 2018), so the estimator is likely asymptotically biased. The task is as follows. Take normal crossing loss $K$ on a box, with SGLD at constant step $\varepsilon$. Give the expansion
$$\lim_{T\to\infty}\mathbb{E}[\hat\lambda_{\text{SGLD}}]-\lambda=b_1\varepsilon+o(\varepsilon)$$
with explicit $b_1$ in terms of $(k_j,h_j,n\beta,\gamma)$, where $k_j$ and $h_j$ are the loss exponents and prior exponents. Then extend this to minibatch noise.

The strongly convex case does not count. Full-batch results do not count if minibatch noise is asked for. The answer can be checked by simulating one- and two-dimensional normal crossing cases.
