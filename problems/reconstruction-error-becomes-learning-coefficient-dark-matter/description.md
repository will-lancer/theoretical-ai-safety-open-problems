In mechanistic interpretability, sparse autoencoders leave an unexplained reconstruction error that hurts model performance, and error nodes absorb everything the decomposition does not explain.

The singular learning theory version works on weights. Here $K(w)$ is the population loss minus its minimum, and the local learning coefficient (LLC) $\lambda(w^*)$ is the real log canonical threshold of $K$ near a local minimum $w^*$; it measures the local complexity of the model, and $L$ denotes the loss value of a solution. Take a decomposition of the weights into blocks $S_1,\dots,S_k$ with refined LLCs $\lambda_{S_i}$. Define the defect $\delta = \lambda - \sum_i \lambda_{S_i}$. It measures how much of the model's complexity the decomposition fails to separate.

The task has three parts. For the toy model of superposition (TMS) and for a 2-layer network with planted modules, compute $\delta$ exactly for (a) the true module partition and (b) a wrong partition. Prove that $\delta = 0$ only for decompositions under which $K$ separates. Then use $\delta$ to score weight decompositions of the kind produced by sparse autoencoders or attribution-based parameter decomposition.

Showing that $\delta$ is small on one random seed does not count.
