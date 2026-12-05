In mechanistic interpretability, sparsity is not a reliable proxy for interpretability. Feature splitting and absorption suggest it fails under strong optimization. Minimum description length (MDL) is proposed as a better proxy, but this is unproven.

In singular learning theory the learning coefficient $\lambda$ already acts as a description length (Urdshals et al., arXiv 2510.12077). So "find the most interpretable decomposition" becomes "find the decomposition of the weights into blocks $S_i$ that minimizes the total description length $\sum_i \lambda_{S_i}$", where $\lambda_{S_i}$ is the refined local learning coefficient of block $S_i$ and the decomposition must reconstruct the loss.

The task: in the toy model of superposition with $n$ features, prove that the parameter decomposition minimizing $\sum_i \lambda_{S_i}$ recovers the true feature directions, or construct a case where it does not.

A related task is to compare this objective directly with the "mechanistic description length" that attribution-based parameter decomposition (APD) minimizes.
