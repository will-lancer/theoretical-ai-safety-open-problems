For a singular model, the Bayes generalization error is $\mathbb{E}[G_n]=\lambda/n+o(1/n)$, where $\lambda$ is the learning coefficient. The coefficient $\lambda$ depends on the prior as well as on the model and the truth.

The task is to find, for a fixed singular model and a fixed class of true distributions, a prior that minimizes the leading coefficient $\lambda$. The alternative is to show that no prior is uniformly optimal.

Watanabe notes that Jeffreys' prior gives larger generalization error in singular models, and that practitioners instead tune ridge or lasso priors.
