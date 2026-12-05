Consider data $X_1,\dots,X_n$ drawn iid from a distribution, with free energy $F_n$ and empirical entropy $S_n$. For analytic models, $F_n=nS_n+\lambda\log n-(m-1)\log\log n+O_p(1)$, where $\lambda$ is the learning coefficient and $m$ its multiplicity. The $O_p(1)$ term hides unspecified constants.

The task is to make this explicit in the normal crossing case. Here the expected loss is $K(w)=\prod_j w_j^{2k_j}$ with a prior proportional to $\prod_j w_j^{h_j}$, so that $\lambda=\min_j\frac{h_j+1}{2k_j}$ and $m$ is the number of minimizing $j$. Given explicit $k_j,h_j$, one wants explicit $n_0$, $C_1$ and $C_2$ such that for all $n\ge n_0$, with probability at least $1-\delta$,
$$|F_n-nS_n-\lambda\log n+(m-1)\log\log n|\le C_1+C_2\sqrt{\log(1/\delta)}.$$

Such bounds matter because any argument about phase transitions compares free energies at finite $n$, where ignored constants can change the conclusion.
