In mechanistic interpretability, attribution methods are often unreliable or can be adversarially manipulated.

Gradient attributions are pointwise and unstable at degenerate points. Susceptibilities are posterior averages, which should make them more stable.

The task: prove a stability bound. Take a weight perturbation of size $\epsilon$ that keeps the loss $K$ fixed, that is, one that moves along the zero set $W_0$. Show that the susceptibility of an observable changes by $O(\epsilon^a)$ for an explicit exponent $a$, while the gradient attribution can change by $O(1)$. Exhibit a case where the change is $O(1)$.
