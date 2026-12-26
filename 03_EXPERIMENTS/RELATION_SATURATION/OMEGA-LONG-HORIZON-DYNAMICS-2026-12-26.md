# Ω Experiment 17 — Long-horizon dynamics and initial conditions
Date: 2026-12-26

## Purpose
Check whether the differences between balanced, centralized, and fragmented initial graphs persist over a longer run, and compare the feedback rule (α=2) with the neutral control (α=0).

## Protocol actually executed
- N = 60 nodes; maximum degree (local capacity) = 4.
- M = 96 undirected edges.
- Initial graph classes: balanced, centralized, fragmented.
- Feedback conditions: α = 0 and α = 2.
- 3 independent trajectories per (initial class, α): 18 trajectories total.
- Each trajectory completed 100,000 successful rewiring operations.
- Checkpoints: 0, 20,000, 50,000, 100,000 successful operations.
- Total: 1,800,000 successful operations and 72 checkpoint records.
- Metrics inspected: degree Gini, isolated nodes, connected components, largest component, algebraic connectivity λ₂, modularity, assortativity, and degree histogram.
- All runs retained 60 nodes, 96 edges, and degree cap 4.

## Results at 100,000 operations

### Feedback α=2
| Initial class | Mean Gini | Mean components | Mean isolated | Mean λ₂ |
|---|---:|---:|---:|---:|
| balanced | 0.1120 | 1.00 | 0 | 0.3172 |
| centralized | 0.1056 | 1.00 | 0 | 0.3326 |
| fragmented | 0.1101 | 1.00 | 0 | 0.2354 |

Gini trajectory:
| Initial class | 20k | 50k | 100k |
|---|---:|---:|---:|
| balanced | 0.1197 | 0.1122 | 0.1120 |
| centralized | 0.1156 | 0.1072 | 0.1056 |
| fragmented | 0.1147 | 0.1120 | 0.1101 |

### Neutral control α=0
| Initial class | Mean Gini | Mean components | Mean isolated | Mean λ₂ |
|---|---:|---:|---:|---:|
| balanced | 0.1683 | 2.33 | 1.33 | 0.0000 |
| centralized | 0.1602 | 2.67 | 1.67 | 0.1099* |
| fragmented | 0.1619 | 3.00 | 1.67 | 0.0000 |

*The reported centralized λ₂ is the mean across three runs. A disconnected graph has λ₂=0; the positive mean reflects that not every individual trajectory was disconnected.

## Interpretation
1. Under α=2, the three initial classes ended with similar degree inequality (Gini about 0.106–0.112), no isolated nodes, and one connected component in the reported means.
2. Under α=0, the networks remained more heterogeneous and fragmented.
3. The feedback rule therefore has a strong effect in this specific rewiring model, including on connectivity, not only on degree distribution.
4. The temporary rise in the balanced α=2 component count at the 50k checkpoint (mean 1.33) followed by one component at 100k indicates structural fluctuations in the sampled trajectories. It does not by itself establish metastability or a characteristic residence time.

## Limitations
- Only 3 seeds per condition: insufficient for strong claims about outcome distributions or rare transitions.
- Four checkpoints are too sparse to calculate meaningful autocorrelation, residence-time distributions, or transition rates.
- Similar summary statistics do not mean the same edges or the same graph were reconstructed.
- Results apply to the specified model and parameterization; they do not establish a universal law or a natural attractor.

## Next experiment
Record a time series every 100–250 successful rewiring operations, increase independent seeds (preferably 10–20 per condition), and preregister regime boundaries using Gini, λ₂, and component count. Then calculate autocorrelation, rolling variance, residence times, and recovery after controlled perturbations.

## Archive note
This report records the already executed 18-trajectory experiment. The accompanying Python file is a reproducibility harness for the stated protocol based on the documented rewiring rule; it is not represented as a byte-for-byte copy of the original interactive execution environment. The reported aggregate values above are the observed run results, not values regenerated during archival.
