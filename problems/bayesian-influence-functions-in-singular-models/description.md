The Bayesian influence function measures how a training sample affects a quantity of interest, through a covariance under the posterior. In practice it is estimated with SGLD, a noisy gradient sampler.

The task is to prove that this estimator is consistent at a degenerate (singular) minimum, with a rate.

Known: Elliott and Murfet prove convergence of a covariance functional in the singular setting. The consistency of the SGLD estimate, with a rate, is the stated gap.
