# Ω-INFO-09 — Distributed interaction memory and structural recovery
Date: 2026-12-25

## Question
Can a network recover damaged topology using interaction history stored locally at its nodes, and how does recovery change when portions of that distributed memory are erased?

## Preregistered-style hypothesis and controls
- H1: distributed endpoint-local interaction traces improve reconstruction of the original topology over a control using only the damaged network's current activity.
- H0: the stored interaction traces do not improve topology recovery.
- Negative control: 100% memory erasure must collapse to the activity-only control.
- Fixed edge-count control: every recovery method restores exactly the original number of edges.
- Seeds: 15000–15029 (30 independent networks).

## Model
- N=24 oscillators; Erdős–Rényi initial graph, p=0.26.
- Coupling K=0.45; external forcing F=0.06; natural frequencies Normal(1.0, 0.2).
- RK4 integration, dt=0.04; 450 steps per phase; measurement over final 250 steps.
- Remove 40% of original edges at random.
- Memory signal: mean absolute pairwise interaction term |sin(theta_i-theta_j)| on actual connected pairs during baseline. Each endpoint stores its own noisy local observation (Gaussian noise SD=0.22). This is an explicit trace of prior interaction, not an emergent memory mechanism.
- Erasure dose is independently applied to each endpoint's record: 0%, 25%, 50%, 75%, 100%.
- If both endpoint records for a candidate pair are erased, that candidate falls back to the current damaged-state activity score.
- Recovery ranks missing edges by score and restores exactly the original edge count.

## Results
Mean edge overlap with original topology:
| Method | Mean overlap | Mean R | Mean state similarity |
|---|---:|---:|---:|
| Activity only | 0.6590 | 0.6662 | 0.7187 |
| Distributed memory, 0% erased | 0.9128 | 0.8106 | 0.7910 |
| Distributed memory, 25% erased | 0.8454 | 0.7970 | 0.7759 |
| Distributed memory, 50% erased | 0.7114 | 0.7433 | 0.7541 |
| Distributed memory, 75% erased | 0.6758 | 0.6791 | 0.7164 |
| Distributed memory, 100% erased | 0.6590 | 0.6662 | 0.7187 |

Paired comparisons of edge overlap against activity-only (n=30):
| Erasure | Difference | 95% CI | p |
|---:|---:|---:|---:|
| 0% | +0.2538 | [0.2393, 0.2683] | 1.37e-25 |
| 25% | +0.1864 | [0.1687, 0.2041] | 2.22e-19 |
| 50% | +0.0524 | [0.0313, 0.0735] | 2.03e-5 |
| 75% | +0.0168 | [0.0040, 0.0295] | 0.0117 |
| 100% | 0.0000 | [0.0000, 0.0000] | 1.0 |

## Interpretation
1. Distributed local interaction history substantially improved reconstruction in this model. With no erased records, mean edge overlap rose from 0.659 to 0.913.
2. The effect declined with memory erasure. At 50% erasure, the advantage remained measurable but was much smaller; at 75%, it was small. At 100%, the result exactly matched the no-memory control.
3. The negative control behaved as expected, and edge counts were held constant.
4. Synchronization R is not interchangeable with topology recovery. The primary endpoint is edge overlap; R and phase-state similarity are secondary system-response metrics.

## Limitations
- The memory trace records interaction intensity on links that existed during baseline. It is distributed across endpoint records, but still encodes historical interaction identity. This does not demonstrate spontaneous memory formation, semantic memory, or autonomous learning.
- The network is small and synthetic; one topology family, one coupling regime, and one damage level were tested.
- Noise SD, topology density, and erasure are model choices. Robustness across these choices remains untested.
- The interaction trace is generated from the known simulated coupling term; a real agent would need a sensor/learning process that estimates interaction evidence without privileged access to the simulator's adjacency matrix.

## Decision
**Supported within this model:** distributed, noisy, endpoint-local traces of past interaction can improve recovery of damaged topology, and the benefit degrades as local memory is erased.

**Not established:** that biological or AGI-like internal memory will spontaneously emerge, or that the mechanism generalizes beyond this simulation.

## Reproduction
Run:
`python omega_info_09.py`
Dependencies: numpy, pandas, scipy.
The script writes raw results, summary statistics, and paired comparisons as CSV files.
