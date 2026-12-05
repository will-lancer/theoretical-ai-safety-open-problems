Susceptibilities measure how the posterior expectation of an observable responds to a small change in the data distribution. Stacked over many components and many data changes they form a response matrix.

In a transformer with 3 million parameters, Baker et al. found that this matrix has low-rank structure and that the structure separates functional modules.

The task is to explain this. Build a toy model in which one can prove a rank bound on the susceptibility matrix in terms of the number of modules.
