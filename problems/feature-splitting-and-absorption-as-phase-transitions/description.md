In mechanistic interpretability, feature splitting and feature absorption appear in sparse autoencoders (SAEs) as the dictionary width grows.

The singular learning theory view is that an SAE is itself a singular statistical model. Split and absorbed configurations are competing minima with different pairs $(L, \lambda)$, where $L$ is the loss and $\lambda$ the learning coefficient. Changing the width or the sample size $n$ moves the posterior between them.

The task: in a toy hierarchical-feature distribution, with one parent feature and two children, compute $(L, \lambda)$ for the split and the absorbed SAE minima. Then derive the width or sample size at which the posterior switches between them.

As a check, train SAEs across widths. The switch should occur where the derivation predicts.
