For an analytic function $K \ge 0$ on a compact set, the zeta function is $\zeta(z)=\int K^z\varphi\,dw$. The real log canonical threshold (RLCT) is minus its largest pole.

The task is to define the RLCT this way in Lean and prove that it equals the volume-scaling exponent. That is the $\lambda$ with $\int_{K<\varepsilon}\varphi \sim c\,\varepsilon^{\lambda}(-\log\varepsilon)^{m-1}$.

The proof uses resolution of singularities. It builds on the Lean formalization of the normal-crossing asymptotics and on the Resolution team's Lean 4 formalization of Hironaka's theorem.
