# Ω Experiment 18 — Time-series stability and recovery after perturbation
Date: 2026-12-26

## Question
Does the α=2 feedback rule produce a persistent statistical regime across different initial graph structures, and does it recover that regime after a controlled topology perturbation better than the α=0 control?

## Preregistered protocol
- Nodes N=60; undirected edges M=96; maximum degree CAP=4.
- Initial classes: balanced, centralized, fragmented.
- Feedback conditions α=0 and α=2.
- 10 independent seeds per class and condition: 60 trajectories.
- 20,000 successful rewiring operations per baseline trajectory.
- Record every 200 successful operations: 101 observations per trajectory, 6,060 baseline records.
- Perturbation: remove 10% of edges, then refill randomly with legal edges until M=96, respecting CAP=4.
- Recovery observation: 5,000 additional successful rewires, sampled every 200 steps.
- Recovery records: 1,500 (25 checkpoints × 60 trajectories), plus 60 immediate post-perturbation records; total stored observations: 7,620 (6,060 baseline + 60 post-perturbation + 1,500 recovery).

### Regime definition fixed before analysis
A sampled state counts as in the target regime only if all conditions hold:
1. exactly one connected component;
2. zero isolated nodes;
3. degree Gini <= 0.13;
4. algebraic connectivity λ₂ >= 0.15.

## Results at 20,000 baseline rewires
| α | Initial class | Mean Gini | Mean components | Mean isolates | Mean λ₂ | Fraction of runs in regime at endpoint |
|---:|---|---:|---:|---:|---:|---:|
| 0 | balanced | 0.1604 | 2.4 | 1.2 | 0.0530 | 0% |
| 0 | centralized | 0.1650 | 3.2 | 2.2 | 0.0000 | 0% |
| 0 | fragmented | 0.1581 | 2.6 | 1.6 | 0.0223 | 0% |
| 2 | balanced | 0.1085 | 1.0 | 0.0 | 0.3154 | 100% |
| 2 | centralized | 0.1117 | 1.0 | 0.0 | 0.3198 | 100% |
| 2 | fragmented | 0.1057 | 1.0 | 0.0 | 0.3101 | 100% |

## Time-series analysis
Sampling interval = 200 successful rewires. Values below are means across 10 trajectories per condition.

| α | Initial class | Gini lag-1 ACF | Gini integrated ACF time (lags to first nonpositive) | λ₂ lag-1 ACF | λ₂ integrated ACF time | Regime occupancy | Mean longest regime run (samples) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | balanced | -0.0489 | 1.0622 | 0.0042 | 1.1338 | 0.0000 | 0.0 |
| 0 | centralized | 0.0048 | 1.0899 | -0.0557 | 1.0508 | 0.0000 | 0.0 |
| 0 | fragmented | 0.0315 | 1.4548 | -0.0421 | 1.0191 | 0.0030 | 0.2 |
| 2 | balanced | -0.0240 | 1.0736 | -0.0219 | 1.0512 | 0.9584 | 51.2 |
| 2 | centralized | -0.0230 | 1.1229 | -0.0398 | 1.0363 | 0.9505 | 43.2 |
| 2 | fragmented | 0.0192 | 1.2503 | 0.0331 | 1.1923 | 0.9634 | 62.3 |

The integrated ACF estimate sums positive autocorrelation terms only, stopping at the first nonpositive lag (maximum 100 lags). Its values near 1–1.45 indicate little measured persistence at the 200-rewire sampling scale. Do not interpret this as proof that all faster dynamics are memoryless.

## Recovery after perturbation
Perturbation protocol: remove 10% of edges and randomly refill to M=96 under the degree cap; then continue the same rewiring rule for 5,000 successful operations.

| α | Initial class | Post-perturbation mean Gini | Mean components | Mean λ₂ | Runs reaching target regime | Mean first sampled recovery |
|---:|---|---:|---:|---:|---:|---:|
| 0 | balanced | 0.163 | 3.2 | 0.000 | 0/10 | not reached |
| 0 | centralized | 0.162 | 2.6 | 0.031 | 0/10 | not reached |
| 0 | fragmented | 0.162 | 2.5 | 0.000 | 0/10 | not reached |
| 2 | balanced | 0.114 | 1.0 | 0.334 | 10/10 | 220 steps |
| 2 | centralized | 0.108 | 1.0 | 0.299 | 10/10 | 200 steps |
| 2 | fragmented | 0.112 | 1.0 | 0.256 | 10/10 | 200 steps |

Recovery time is interval-censored by the 200-step sampling cadence: the first observed qualifying point was at 200 or 400 operations; the table reports the observed first qualifying checkpoint after the perturbation. These are not exact transition times.

## Interpretation
1. Under this model and these parameters, α=2 consistently produces a connected, relatively balanced statistical regime from all three tested initial classes.
2. α=0 does not produce the same regime in this protocol.
3. After topology perturbation and restoration of edge count, all α=2 runs reached the preregistered regime quickly; none of the α=0 runs did within 5,000 steps.
4. The near-zero lag-1 autocorrelations do not contradict regime stability: the regime is defined by broad structural statistics, while individual edges can continue changing.
5. This supports a model-specific attractor-like statistical regime, not a universal law of nature. The tested state space and parameter range remain limited.

## Important limitations
- Only 10 independent seeds per condition.
- ACF is measured at 200-rewire intervals; faster correlations are unresolved.
- Regime occupancy depends on the preregistered thresholds; sensitivity to nearby thresholds should be tested.
- Perturbation restores edge count using random legal edges. This tests recovery after topology randomization at fixed resource, not survival under permanent resource loss.
- The previous topology is not reconstructed; only the aggregate regime is tested.
- Results apply only to this graph model, rewiring rule, N, CAP, M, and α values.

## Next test
Run threshold-sensitivity checks and a broader α sweep (for example 0, 0.5, 1, 1.5, 2, 3), then test perturbation severity and resource loss separately. Preserve the distinction between statistical-regime recovery and restoration of exact topology.
