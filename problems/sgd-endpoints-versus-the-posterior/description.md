Take a concrete singular model, such as a deep linear network or the loss $K(w)=(w_1w_2)^2$. Here $K(w)$ is the expected log-likelihood ratio between an optimal parameter and $w$, and $L$ is the training loss with $n$ samples. Run SGD with step size $\eta$ and batch size $B$.

The question is whether the stationary law of SGD is proportional to $\exp(-n\beta_{\text{eff}} L)\,\varphi_{\text{eff}}$ for some effective inverse temperature $\beta_{\text{eff}}$ and effective prior $\varphi_{\text{eff}}$. If it is, compute both. If not, show that it fails.

This is open. Hennick and De Baerdemacker argue that the local steady state of SGD is a tempered posterior weighted by accessibility constraints. That is a heuristic backed by experiments, not a theorem for a named model.

A result does not count if it treats only continuous-time SDEs with isotropic noise, or only strongly convex losses.
