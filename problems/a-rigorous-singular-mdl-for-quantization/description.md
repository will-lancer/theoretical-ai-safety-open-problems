Fix a uniform grid of spacing $\delta$ on the weight space. Let $K$ be the loss function and $w^*$ a minimum. Consider the minimal number of bits needed to encode some grid point $w$ with $K(w) - K(w^*) \le \varepsilon$.

The task is to prove upper and lower bounds on this number of the form $\lambda\log_2(1/\varepsilon) - (m-1)\log_2\log(1/\varepsilon) + O(1)$. Here $\lambda$ is the learning coefficient and $m$ its multiplicity. The dependence on $\delta$ must be explicit.

Known: Urdshals et al. derive a singular minimum description length principle and find empirical correlations.

Statements about volume without an actual encoding do not count. A continuous code length with no grid does not count either.
