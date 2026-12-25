# Ω-INFO-15 — Adaptive Channels, Capacity Pressure, and Context Reconvergence
Date: 2026-12-26

## Executive result
Executed successfully with 180 independent streams (60 seeds at each of three noise levels), 288 observations per stream, and seven memory/control methods. The run produced 1,260 seed-method rows. The adaptive state/trajectory gate improved over fixed concatenated features at medium and high noise, but not at low noise. The dynamic split/merge prototype failed an important test: C1 and C2 were already co-resident in one memory slot before their response signatures converged in all 180 streams. Therefore this run does not demonstrate successful delayed merging; it exposes premature context conflation.

## Question
Can a bounded memory with four slots choose between state and trajectory information online, survive six-context capacity pressure, and recognize when two previously distinct response contexts converge?

## Synthetic environment
- Six latent contexts: A, B, C1, C2, D, E.
- C1 and C2 have identical cue centres but different response centres in the initial phase.
- In the later phase, C1 and C2 retain the same cue but their response centres converge to [0, 0].
- Sequence: A, B, C1, C2, D, E, C1, C2, A, B, D, E, C1, C2, C1, C2, A, B.
- 16 observations per block; 18 blocks; 288 observations per stream.
- Noise SD: 0.25, 0.60, 1.00.
- Seeds 15000–15059 at each noise level.
- All prototype memories have four slots and LRU eviction when full.
- Context labels are hidden from all learners. Labels are used only for stream generation and post-hoc diagnostics/oracle.
- Adaptive gate compares past exponentially weighted prediction errors from separate state and trajectory memories; it selects one channel before observing the current target, then updates both channel losses.
- Dynamic memory uses concatenated cue/trajectory features, a response-space K-means split heuristic, and a cue-plus-response centroid merge heuristic.
- Baselines: state-only, trajectory-only, fixed combined, adaptive gate, dynamic memory, no-memory running mean, and oracle context-labelled upper bound.

## Main results
Mean prediction MSE (lower is better):

| Noise SD | State only | Trajectory only | Combined fixed | Adaptive gate | Dynamic memory | No memory | Oracle |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.7995 | 0.6150 | **0.4713** | 0.4915 | 0.8764 | 2.0510 | 0.4405 |
| 0.60 | 1.1738 | 1.0397 | 0.9087 | **0.8706** | 0.9217 | 2.3608 | 0.7633 |
| 1.00 | 2.4456 | 2.2686 | 2.3685 | **2.1165** | 2.3533 | 3.0210 | 1.4586 |

Paired comparisons (mean delta = first method MSE minus second method MSE):
- Noise 0.25: combined fixed − adaptive gate = −0.02015, 95% CI [−0.02607, −0.01423], p=5.59e-09. Fixed combined was better.
- Noise 0.60: combined fixed − adaptive gate = +0.03813, 95% CI [0.02621, 0.05006], p=2.80e-08. Adaptive gate was better.
- Noise 1.00: combined fixed − adaptive gate = +0.25203, 95% CI [0.20478, 0.29929], p=2.13e-15. Adaptive gate was better.
- Dynamic memory was worse than fixed combined at noise 0.25 (delta +0.40506, p=1.29e-64) and 0.60 (delta +0.01297, p=0.0042); at noise 1.00 the difference was not significant (delta +0.01519, p=0.255).

## Adaptive gate behaviour
Across all 51,840 observations, the gate selected state 32,674 times (63.0%) and trajectory 19,166 times (37.0%). The gate is causal in this simulation: channel selection uses prior prediction errors, not the current target. This supports testing adaptive channel selection further, but does not establish general superiority; at low noise fixed combined features were slightly better.

## Capacity and recovery
Six contexts compete for four slots. Mean LRU evictions per stream:
- State only: 9.05 / 7.50 / 2.38 at noise 0.25 / 0.60 / 1.00.
- Trajectory only: 10.15 / 9.17 / 0.63.
- Fixed combined: 24.05 / 18.82 / 1.33.
- Dynamic memory: 12.00 / 12.68 / 1.82.

Mean recovery latency for the returning A block (first observation below the pre-registered threshold; 16 means no hit in the block):
- Adaptive gate: 1.85 / 1.85 / 0.83 observations.
- Fixed combined: 2.03 / 2.25 / 0.97.
- Dynamic memory: 3.53 / 2.32 / 1.00.
- No memory: 16.00 / 11.38 / 2.47.

This recovery metric is a threshold-crossing diagnostic within the final A block, not an isolated recall trial.

## Split/merge diagnostics
Across 180 streams:
- 52 split events; 2 were false by the post-hoc majority-label diagnostic (3.8%).
- 3,504 merge events; 19 were false by the post-hoc incompatible-response diagnostic (0.54%).
- Intended C1↔C2 merge events after response convergence: 5 total.
- Critical failure: C1 and C2 were already co-resident in one dynamic-memory slot before convergence in all 180/180 streams (60/60 at each noise level). The system therefore conflated them early rather than preserving them separately and merging them only after their responses converged.
- At low and medium noise, no split events occurred, despite the pre-convergence conflation. The four-slot capacity and feature-distance assignment prevented the split heuristic from repairing it.
- At high noise, splitting activated more often, but this is not evidence of robust context discovery; noise can produce apparent multimodality.

The low false-merge event percentage must not be read as a low overall false-conflation rate: the co-residence diagnostic reveals systematic premature aliasing that the merge-event counter alone misses.

## Interpretation
1. A causal adaptive gate is promising: it selects state more often overall, but shifts toward trajectory as noise rises and outperforms fixed concatenation at medium/high noise.
2. State and trajectory should remain separately addressable. The best channel depends on noise and context; a single fixed concatenation is not consistently optimal.
3. Four memory slots are insufficient for this six-context task without a robust prioritization/eviction strategy.
4. The current dynamic split/merge implementation is not acceptable as a context manager. It prematurely aliases C1 and C2 in every stream and does not reliably wait for response convergence before merging.
5. This is a synthetic benchmark, not biological memory or AGI evidence.

## Decision
Keep separate STATE and TRAJECTORY memory channels and continue investigating a causal adaptive gate. Do not adopt the current dynamic merge/split mechanism. The next experiment should replace concatenated-distance assignment with separate state and trajectory compatibility tests, add a protected response-signature check before context association, and test capacity-aware eviction independently from merge/split. The acceptance criterion should require C1 and C2 to remain separate before convergence and become associated only after sustained post-convergence evidence.

## Reproducibility
The Python script generates all four CSV files in its own directory. The raw table contains 1,260 rows (180 streams × 7 methods); event diagnostics contain 180 rows. Dependencies: NumPy, pandas, SciPy, scikit-learn.