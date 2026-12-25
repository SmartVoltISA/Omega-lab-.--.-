# Ω-INFO-10C — Unsupervised Context Inference and Movable Memory
Date: 2026-12-25
Status: completed synthetic simulation; conclusions are limited to this model.

## Question
Can a system infer a latent context from noisy observations, activate the matching memory trace, and abstain when context assignment is uncertain?

## Hypotheses
H1: inferred context-indexed dynamic memory accelerates A2 recovery vs no memory when cues are informative.
H2: one global memory interferes with learning B after A.
H3: deliberately misassigned memory impairs recovery.
H4: increasing cue noise degrades context inference and the benefit of dynamic memory.
H0: context-indexed memory does not reliably reduce A2 recovery steps.

## Protocol
- Synthetic reconstruction task: two undirected graphs, N=24, each with 48 edges among 276 possible pairs.
- Sequence A1 → B → A2; 60 seeds (21000–21059), four cue-noise SDs (0.5, 1.5, 3.5, 5.0), 240 seed/noise cases.
- 160 learning steps per phase; 16 sampled edges per step; evaluation every 4 steps.
- Recovery: target overlap ≥0.70 for three consecutive evaluations.
- Inference receives 12 noisy cue samples per phase, averages them, then uses online nearest-prototype novelty detection. No A/B labels are supplied to the inference mechanism.
- A new prototype is created if nearest distance >2.3. If the distance margin is <0.45, inference abstains and no memory bank is activated.
- Methods: no memory; global static memory; inferred context-indexed dynamic memory; deliberately misassigned context memory; oracle context (upper-bound control with hidden labels).
- Memory is engineered and explicitly stored as graph-score vectors. Inactive context memory decays by 10% at each update. This is not emergent memory.
- Fixed seeds and common random-number streams for fair task comparisons.

## Results — mean steps to recovery
| Cue SD | Method | A1 | B | A2 |
|---:|---|---:|---:|---:|
| 0.5 | No memory | 8.20 | 8.27 | 8.20 |
| 0.5 | Global static | 8.20 | 23.80 | 6.93 |
| 0.5 | Inferred dynamic | 8.20 | 8.27 | 4.00 |
| 0.5 | Misassigned | 8.20 | 23.80 | 21.07 |
| 0.5 | Oracle | 4.00 | 4.00 | 4.00 |
| 1.5 | No memory | 8.20 | 8.27 | 8.20 |
| 1.5 | Global static | 8.20 | 23.80 | 6.93 |
| 1.5 | Inferred dynamic | 8.20 | 8.27 | 4.00 |
| 1.5 | Misassigned | 8.20 | 23.80 | 21.07 |
| 1.5 | Oracle | 4.00 | 4.00 | 4.00 |
| 3.5 | No memory | 8.20 | 8.27 | 8.20 |
| 3.5 | Global static | 8.20 | 23.80 | 6.93 |
| 3.5 | Inferred dynamic | 8.20 | 8.27 | 4.93 |
| 3.5 | Misassigned | 8.20 | 23.80 | 19.60 |
| 3.5 | Oracle | 4.00 | 4.00 | 4.00 |
| 5.0 | No memory | 8.20 | 8.27 | 8.20 |
| 5.0 | Global static | 8.20 | 23.80 | 6.93 |
| 5.0 | Inferred dynamic | 8.20 | 8.27 | 7.27 |
| 5.0 | Misassigned | 8.20 | 23.80 | 16.60 |
| 5.0 | Oracle | 4.00 | 4.00 | 4.00 |

## Context inference accuracy
- Cue SD 0.5: A1 100%, B 100%, A2 100%.
- Cue SD 1.5: A1 100%, B 100%, A2 100%.
- Cue SD 3.5: A1 100%, B 100%, A2 90%.
- Cue SD 5.0: A1 100%, B 100%, A2 70%.

## Paired A2 comparisons
Steps saved = no-memory steps minus method steps.
- Inferred dynamic, SD 0.5 and 1.5: +4.20; 95% CI [3.97, 4.43], n=60, p<1e-40.
- Inferred dynamic, SD 3.5: +3.27; 95% CI [2.36, 4.17], n=60, p<1e-8.
- Inferred dynamic, SD 5.0: +0.93; 95% CI [-0.76, 2.63], n=60, p=0.275; not significant.
- Misassigned context is worse than no memory at every tested noise level.
- Global static memory requires 23.80 steps to learn B, compared with 8.27 for no memory.
- At highest noise, A2 context recognition falls to 70%; the dynamic-memory advantage is no longer statistically established.

## Interpretation
The model supports a conditional result: context-indexed memory can accelerate reactivation of a previously learned structure when context cues are informative. A global memory can interfere when conditions change. Activating the wrong memory is harmful. At high cue noise, context recognition degrades and the benefit disappears.

This does not establish general intelligence, biological memory, or self-generated memory. Contexts are represented by fixed synthetic cue distributions; prototypes and graph traces are engineered. The task is deliberately small and stable. The oracle is an upper-bound control, not a realistic agent.

## Limitations / next experiments
1. Increase context count beyond two; test overlapping and gradually changing contexts.
2. Test contexts whose cue distributions overlap or drift over time.
3. Measure calibration and abstention quality, not only classification accuracy.
4. Compare fixed decay with adaptive consolidation, retrieval, and transfer across related contexts.
5. Build context representations from interaction histories rather than predefined cue vectors.
6. Test reorganization without catastrophic interference and persistence of latent traces during long inactive periods.

## Reproducibility
Run `python omega_info_10c.py` with NumPy, pandas, SciPy. It writes seed-level results, aggregate summary, context diagnostics, and paired comparisons as CSV files. Parameters and seeds are fixed in the script.
