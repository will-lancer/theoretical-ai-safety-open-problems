In mechanistic interpretability, sparse autoencoders treat features as an unstructured bag, but geometric relationships between features seem meaningful.

In the toy model of superposition (TMS), the feature geometry, the $k$-gons, is exactly the set of critical points of the loss. Their local learning coefficients decide the posterior's preference (Chen et al., arXiv 2310.06301).

The conjecture: among equal-loss arrangements, the realized feature geometry minimizes the local learning coefficient $\lambda$. The task is to prove it for TMS with $n$ features in 2 hidden dimensions, which needs a full computation of local learning coefficients of the critical points, and then to test it in 3 hidden dimensions.
