# Ω — Symmetric competition and spontaneous degree heterogeneity

Date: 2026-12-26  
Status: Python simulations executed. Results are observations about these models, not laws of nature.

## Question
Can limited relation capacity and competition create centre/periphery-like degree heterogeneity when all entities are identical, pair selection is uniform, and no node is predesignated?

## Model A — one global pool
All nodes are identical. There is one global limit K on the total number of undirected relations. Candidate pairs are sampled uniformly. A new unique pair consumes one slot; duplicates are ignored. There are no local degree limits, preferential selection, node attributes, weights, reinforcement, decay, or rewiring. Stop when K unique relations exist. 40 seeds per condition.

| N | K | Mean degree | Degree SD | Gini | Mean max degree | Mean isolated |
|---:|---:|---:|---:|---:|---:|---:|
| 30 | 30 | 2.000 | 1.351 | 0.3645 | 5.275 | 3.350 |
| 30 | 75 | 5.000 | 1.976 | 0.2200 | 9.400 | 0.150 |
| 100 | 100 | 2.000 | 1.377 | 0.3758 | 6.150 | 13.075 |
| 100 | 250 | 5.000 | 2.169 | 0.2404 | 11.400 | 0.725 |
| 300 | 300 | 2.000 | 1.394 | 0.3808 | 6.925 | 39.500 |
| 300 | 750 | 5.000 | 2.188 | 0.2439 | 12.150 | 1.675 |

## Model B — equal local capacity
All nodes have the same maximum degree c. Candidate pairs are sampled uniformly. A relation is accepted only if both endpoints have remaining capacity. 20,000 candidate interactions per run; 40 seeds per condition. No preferential selection, node attributes, weights, reinforcement, decay, or rewiring.

| N | Per-node cap | Mean edges | Mean degree | Degree SD | Gini | Mean isolated | Mean at cap |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 30 | 4 | 59.35 | 3.9567 | 0.1977 | 0.0105 | 0 | 29.025 |
| 100 | 4 | 199.525 | 3.9905 | 0.0777 | 0.0024 | 0 | 99.275 |
| 300 | 4 | 597.575 | 3.9838 | 0.1520 | 0.0040 | 0 | 296.350 |
| 30 | 8 | 119.00 | 7.9333 | 0.2891 | 0.0080 | 0 | 28.575 |
| 100 | 8 | 398.90 | 7.9780 | 0.1748 | 0.0027 | 0 | 98.725 |
| 300 | 8 | 1196.40 | 7.9760 | 0.2007 | 0.0030 | 0 | 295.200 |

## Interpretation
1. A global finite pool with uniform random allocation creates unequal node degrees through statistical allocation alone. The resulting high-degree nodes are incidental; no node identity is privileged.
2. Equal local capacity strongly suppresses degree heterogeneity. Nearly all nodes reach the same degree.
3. These two forms of scarcity behave differently: global scarcity permits uneven allocation, while equal local limits regularize the degree distribution.

## Conclusion
In these models, limited capacity alone can produce incidental degree inequality under a global pool, but it does not establish a stable, identity-based centre. Equal per-node capacity tends toward a nearly regular network. A persistent organized centre requires additional mechanisms not included here.

## Limitations
Abstract graph simulations only; no empirical physical system tested. Results are averages over 40 seeds per condition and the tested sizes/capacities. The global-pool model stops at K unique edges and has no ongoing turnover. No universal scaling law is inferred.

## Reproduction
Run `omega_symmetric_competition_v1.py` with Python, NumPy and pandas. The script contains model definitions, seed ranges and summary calculations.
