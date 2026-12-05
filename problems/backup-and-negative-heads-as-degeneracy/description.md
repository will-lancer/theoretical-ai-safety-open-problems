In mechanistic interpretability, metrics that maximize task performance miss components that suppress behavior, or that compensate when other components are ablated (backup heads and negative heads).

In singular learning theory, redundant implementations create extra flat directions in the loss $K$, which lowers the learning coefficient $\lambda$. Singular learning theory may therefore predict that the posterior prefers redundancy. A clean yes would explain backup heads.

The task: in a toy model with two heads that can each implement a task, compute $\lambda$ for "one head does it" and for "both do it redundantly". Determine which one the posterior selects.

As a check, train and ablate. The predicted phase should show compensation.
