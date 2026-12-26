# Ω Experiment 20 — Refined resource/feedback transition map
Date: 2026-12-26

## Research question
Map the interaction between relation capacity M and feedback strength α near the transition region identified in Experiment 19.

## Protocol
- Nodes N=60; maximum degree CAP=4; undirected simple graph.
- Resource levels M={72,78,84,90,96}.
- Feedback strengths α={1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8,1.9,2.0}.
- 20 independent seeds per (M,α) pair.
- 1,100 independent trajectories total.
- Each trajectory completed 20,000 successful rewiring operations.
- Total successful operations: 22,000,000.
- Endpoint metrics: degree Gini, connected components, isolated nodes, algebraic connectivity λ₂, maximum degree, edge count.
- Regime criterion fixed before run: one connected component, zero isolated nodes, Gini <= 0.15, λ₂ >= 0.05.
- Every run retained exactly M edges and maximum degree <=4.

## Regime attainment rate
Each cell is the fraction of 20 independent seeds satisfying the full regime criterion at the 20,000-step endpoint.

| α | M=72 | M=78 | M=84 | M=90 | M=96 |
|---:|---:|---:|---:|---:|---:|
| 1.0 | 0.00 | 0.00 | 0.00 | 0.25 | 1.00 |
| 1.1 | 0.00 | 0.00 | 0.05 | 0.35 | 0.95 |
| 1.2 | 0.00 | 0.05 | 0.15 | 0.55 | 0.90 |
| 1.3 | 0.00 | 0.00 | 0.15 | 0.55 | 0.95 |
| 1.4 | 0.00 | 0.00 | 0.05 | 0.70 | 0.95 |
| 1.5 | 0.00 | 0.05 | 0.40 | 0.80 | 0.95 |
| 1.6 | 0.00 | 0.05 | 0.35 | 0.90 | 1.00 |
| 1.7 | 0.00 | 0.20 | 0.55 | 0.95 | 1.00 |
| 1.8 | 0.00 | 0.20 | 0.70 | 0.95 | 1.00 |
| 1.9 | 0.05 | 0.25 | 0.75 | 1.00 | 1.00 |
| 2.0 | 0.05 | 0.20 | 0.80 | 0.95 | 1.00 |

## Mean endpoint metrics by resource level

| α | M | Gini | Components | Isolated | λ₂ | Regime rate |
|---:|---:|---:|---:|---:|---:|---:|
| 1.0 | 72 | 0.228 | 3.45 | 2.00 | 0.011 | 0.00 |
| 1.0 | 78 | 0.207 | 2.45 | 1.25 | 0.010 | 0.00 |
| 1.0 | 84 | 0.180 | 1.40 | 0.40 | 0.088 | 0.00 |
| 1.0 | 90 | 0.155 | 1.25 | 0.20 | 0.160 | 0.25 |
| 1.0 | 96 | 0.133 | 1.00 | 0.00 | 0.305 | 1.00 |
| 1.5 | 72 | 0.193 | 2.15 | 0.95 | 0.015 | 0.00 |
| 1.5 | 78 | 0.177 | 1.60 | 0.45 | 0.046 | 0.05 |
| 1.5 | 84 | 0.156 | 1.15 | 0.15 | 0.133 | 0.40 |
| 1.5 | 90 | 0.136 | 1.10 | 0.10 | 0.200 | 0.80 |
| 1.5 | 96 | 0.125 | 1.05 | 0.05 | 0.283 | 0.95 |
| 2.0 | 72 | 0.170 | 1.45 | 0.25 | 0.035 | 0.05 |
| 2.0 | 78 | 0.154 | 1.30 | 0.25 | 0.073 | 0.20 |
| 2.0 | 84 | 0.139 | 1.00 | 0.00 | 0.170 | 0.80 |
| 2.0 | 90 | 0.126 | 1.05 | 0.05 | 0.209 | 0.95 |
| 2.0 | 96 | 0.109 | 1.00 | 0.00 | 0.302 | 1.00 |

## First tested α reaching at least 80% regime attainment
- M=72: not reached in α∈[1.0,2.0].
- M=78: not reached in α∈[1.0,2.0].
- M=84: α=2.0.
- M=90: α=1.5.
- M=96: α=1.0.

## Interpretation
1. The transition is not controlled by α alone. Resource capacity and feedback strength interact.
2. At M=96, even α=1.0 reached the endpoint regime in all 20 runs.
3. At M=90, α=1.5 was the first tested value reaching 80% attainment.
4. At M=84, only α=2.0 reached 80% attainment in this tested grid.
5. At M=72 and M=78, the 80% level was not reached in the tested α range.
6. The non-monotonic small differences between adjacent α values (for example at M=84) are compatible with finite-seed variability; do not infer a perfectly smooth phase boundary.

## Limitations
- 20 seeds per cell provide a useful first map, not definitive probabilities.
- Classification uses a single endpoint at 20,000 steps; this does not prove long-term persistence or dynamic stability.
- The thresholds Gini<=0.15 and λ₂>=0.05 are operational definitions, not universal physical constants.
- The graph model is a simplified rewiring system. No claim about natural systems follows without independent empirical validation.
- No resource-loss or damage-recovery test was included in this experiment; those are separate protocols.

## Next experiment
Increase seeds around the transition cells (M=78,84,90), sample trajectories at multiple checkpoints, and test sensitivity to regime thresholds. A further α sweep beyond 2.0 should be run only after checking whether stronger feedback causes overspecialization or other adverse structural effects.
