Fix a truth and consider two-layer tanh networks with $H$ hidden units that realize it. Let $\lambda(H)$ be the learning coefficient of the width-$H$ model, minus the largest pole of $\int K(w)^z\varphi(w)\,dw$.

The task is to decide whether $\sup_H\lambda(H)<\infty$, and to give the growth rate in $H$ if it is not.

For deep ReLU networks, Nagayasu and Watanabe show that the free energy stays bounded when the network is larger than necessary.
