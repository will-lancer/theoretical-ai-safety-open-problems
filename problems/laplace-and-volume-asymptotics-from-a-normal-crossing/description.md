Take $K(w)=\prod_j w_j^{2k_j}$ on the box $[0,1]^d$, with prior $\prod_j w_j^{h_j}$. Let $Z(n)=\int e^{-nK}\varphi$ and $\lambda = \min_j \frac{h_j+1}{2k_j}$, and let $m$ be the number of indices attaining that minimum.

The task is to prove in Lean that $Z(n) \sim c\,n^{-\lambda}(\log n)^{m-1}$, with the constant $c$ explicit.

This is self-contained and needs no resolution of singularities. It is the analytic core of every formula in singular learning theory, so it is a natural first formalization target. The Resolution team has a large Lean 4 formalization of Hironaka's theorem, so check what they release first.
