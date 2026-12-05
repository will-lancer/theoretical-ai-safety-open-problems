Take a normal crossing loss $K(w)=\prod_j w_j^{2k_j}$ with a prior proportional to $\prod_j w_j^{h_j}$. The learning coefficient is then $\lambda=\min_j\frac{h_j+1}{2k_j}$. It is a single number and does not record every detail of the resolution of singularities.

The task is to compute the limit of $n$ times the posterior covariance matrix of the per-sample losses. One should then show which features of the resolution this limit recovers that $\lambda$ does not, for example which $k_j$ and which coordinates.
