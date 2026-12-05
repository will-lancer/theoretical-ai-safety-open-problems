In mechanistic interpretability, fine-tuning seems to make shallow changes, so safety training can be undone cheaply.

In singular learning theory, fine-tuning on few samples moves the weights $w$ within a degenerate basin. Leaving the basin needs enough data to cross the free-energy barrier, which sets a threshold sample size $n^*$ given by the free-energy crossing formula for two competing basins.

The task: prove that fine-tuning with $n_{\text{ft}} < n^*$ samples leaves the local learning coefficient unchanged with high probability, and that the basin can be re-entered with $O(n^*)$ samples.
