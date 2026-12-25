# Ω-INFO-12 — Online Context Formation and Trajectory Feature Ablation
Date: 2026-12-26
Status: completed pilot simulation; do not interpret as a full validation of merge/split memory.

## Research question
Do response signatures and trajectory information help a system form reusable contexts from a stream, including recurring contexts and contexts with similar cues but different responses?

## Synthetic task
- Four latent regimes: A, B, C1, C2.
- A recurs after B and at the end; C1 and C2 share the same cue center but have different response centers.
- 30 seeds per noise level; noise SD = 0.25, 0.60, 1.00.
- 8 observations per block, 84 blocks per stream.
- Online DP-means-style prototype assignment with a fixed novelty threshold; clusters with fewer than four observations are pruned.
- Feature ablations: cue only; cue+response; cue+response plus smoothed block displacement (trajectory feature).
- ARI measures agreement between inferred clusters and latent regimes. Cluster count measures fragmentation/over-merging.

## Results
| Noise SD | Feature set | Mean ARI | Mean clusters |
|---:|---|---:|---:|
| 0.25 | Cue only | 0.821 | 3.00 |
| 0.25 | Cue + response | 1.000 | 4.00 |
| 0.25 | Cue + response + trajectory | 0.881 | 11.07 |
| 0.60 | Cue only | 0.647 | 4.40 |
| 0.60 | Cue + response | 0.473 | 11.93 |
| 0.60 | Cue + response + trajectory | 0.350 | 22.47 |
| 1.00 | Cue only | 0.257 | 8.37 |
| 1.00 | Cue + response | 0.174 | 26.60 |
| 1.00 | Cue + response + trajectory | 0.102 | 49.17 |

## Findings
1. Response signatures are essential in the low-noise case: C1 and C2 have the same cue center but distinct response patterns. Cue-only clustering merges them.
2. Adding raw smoothed displacement as another ordinary clustering feature causes fragmentation, even at low noise. At noise SD 0.25, mean cluster count rises from 4 to 11.07 and ARI falls from 1.0 to 0.881.
3. At medium/high noise, the fixed-threshold prototype method fragments badly. This is a limitation of the current novelty rule, not evidence that trajectory memory is intrinsically harmful.
4. The trajectory signal should not simply be concatenated with current state and treated as another equally weighted coordinate. It needs a separate, slower memory channel with confidence, decay, and transition-specific retrieval.

## What this pilot does NOT establish
- It does not implement a true structural merge operator or a variance-driven split operator. Reuse of a prototype is implicit; explicit merge/split remains untested.
- It does not implement a persistent transition graph or demonstrate transfer of trajectory memory.
- The contexts and signal distributions are synthetic and known to the experiment designer.
- This is not emergent memory, biological memory, or AGI.

## Next preregistered test: Ω-INFO-13
Implement separate state memory and trajectory memory:
- state memory stores context prototypes and response signatures;
- trajectory memory stores transitions between context states, with confidence and timestamps;
- merge only when both state similarity and response/transition compatibility pass thresholds;
- split only when persistent multimodality and predictive disagreement both exceed thresholds;
- uncertain cases abstain rather than create a new context immediately.
Compare no-memory, state-only, trajectory-only, combined, shuffled-transition negative control, and oracle upper bound. Match memory capacity and update budget. Measure ARI, cluster count, false split/merge rate, next-state prediction, recovery latency, and robustness under noise/drift.

## Reproducibility
Run `python omega_info_12.py` with NumPy, pandas, scikit-learn. Fixed seeds 100–129. The script writes seed-level CSV and aggregate summary.
