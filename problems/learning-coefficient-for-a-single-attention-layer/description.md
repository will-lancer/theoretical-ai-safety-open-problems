Consider one-layer linear self-attention trained on in-context linear regression. Fix a parametrization with separate key-query and value-projection matrices, written $W_{KQ}$ and $W_{PV}$, and a truth realizable by the model. The learning coefficient $\lambda$ is the largest pole, taken up to sign, of $\zeta(z)=\int K(w)^z\varphi(w)\,dw$, where $K$ is the expected loss gap to the true parameter. The multiplicity $m$ is the order of that pole.

The task is the exact pair $(\lambda,m)$. A second target is the same for softmax attention with a fixed context length. No exact result seems to be known.

Merging the key-query factors into a single matrix removes the singularity under study, so it does not count. If the factorized model reduces to a product of matrices, the answer must agree with the known reduced-rank regression and deep linear network values.
