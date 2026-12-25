# Ω-INFO-14 — Dynamic Context Memory: Capacity, Recovery, and Split Test
Date: 2026-12-26

## Status
Executed locally from a saved Python script. The standalone script exited with code 0 and generated the seed-level CSV (1,260 method/seed rows), summary, and paired comparisons. The experiment is synthetic and model-limited.

## Preregistered question
Can a bounded online memory use current state and recent trajectory to retrieve prior contexts, tolerate a long absence, and split persistently multimodal response memories without access to ground-truth context labels?

## Design
- Four hidden contexts: A, B, C1, C2.
- C1 and C2 share the same cue centre but have different response centres.
- Sequence: A → B → A → C1 → C2 → C1 → C2 → B → A.
- 20 observations per block; the final A returns after six intervening blocks.
- Noise SD: 0.25, 0.60, 1.00.
- 60 independent seeds per noise level (14000–14059); 180 streams total.
- Every prototype memory has a maximum of four slots. Prediction is made before the current response is used for updating.
- Methods: no-memory running mean; state-only; trajectory-only (previous cue + previous response); combined fixed; combined dynamic (response-bimodality split and compatibility merge); shuffled-trajectory negative control; oracle context-labelled upper bound.
- The learner does not receive context labels. Labels are used only to generate the synthetic stream and to define the oracle comparator.

## Online memory rules
Input features are state cue, previous cue/response, or their concatenation. A new prototype is created when RMS distance from the nearest prototype exceeds 2.8 × noise, unless the four-slot capacity is full. Dynamic mode additionally:
- splits a prototype when two-cluster K-means on its stored response vectors finds two groups of at least 10 observations each and response-centroid RMS separation exceeds 2.0 × noise;
- merges two prototypes only when both input-centroid and response-centroid RMS distances are below 0.75 × noise.
The split/merge checks use observed inputs and responses, not hidden labels.

## Main results
Mean prediction MSE across 60 seeds:

| Noise SD | State only | Trajectory only | Combined fixed | Combined dynamic | No memory | Oracle |
|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 1.2679 | 0.4879 | 0.7761 | 0.7761 | 2.1024 | 0.1492 |
| 0.60 | 1.6149 | 0.8053 | 1.0204 | 1.0203 | 2.4141 | 0.4727 |
| 1.00 | 2.6400 | 2.1134 | 2.3248 | 2.1422 | 3.0779 | 1.1702 |

Paired comparison: positive delta below means the first method has greater MSE (worse) than the second.

| Noise | Comparison | Mean MSE delta | 95% CI | p |
|---:|---|---:|---:|---:|
| 0.25 | Combined fixed − trajectory only | +0.2882 | [0.1947, 0.3818] | 6.88e-08 |
| 0.60 | Combined fixed − trajectory only | +0.2151 | [0.1500, 0.2801] | 1.21e-08 |
| 1.00 | Combined fixed − dynamic | +0.1826 | [0.1109, 0.2543] | 3.82e-06 |
| 0.25 | Shuffled trajectory − trajectory only | +1.5904 | [1.5639, 1.6168] | 3.10e-72 |
| 0.60 | Shuffled trajectory − trajectory only | +1.4173 | [1.3653, 1.4694] | 3.73e-52 |
| 1.00 | Shuffled trajectory − trajectory only | +0.9507 | [0.8962, 1.0052] | 4.21e-41 |

Dynamic-operation diagnostic:
- Noise 0.25: 0 split events, 0 merge events across 60 streams.
- Noise 0.60: 1 split event, 0 merge events.
- Noise 1.00: 93 split events total (mean 1.55 per stream), 0 merge events.
- No condition activated the merge rule. Therefore this experiment did **not** validate merging; it only exercised splitting, mostly at high noise.

## Interpretation
1. State and trajectory are not interchangeable. In this sequence, trajectory-only retrieval outperformed fixed combined features at low and medium noise. Adding channels can dilute a useful signal when feature scaling and capacity are fixed.
2. The shuffled-trajectory control performed much worse than true trajectory memory. Temporal correspondence matters in this constructed task; arbitrary previous-state information is not equivalent to a real transition.
3. Dynamic splitting improved over fixed combined memory at high noise (paired mean MSE reduction 0.1826; 95% CI [0.1109, 0.2543]). It did not improve at low or medium noise.
4. This is not proof that splitting is generally beneficial. The split criterion is a simple response-space K-means heuristic; high noise can itself create apparent multimodality. False-split rate was not directly quantified against labels in this run.
5. No merge event occurred. The merge rule remains untested and must not be described as validated.
6. The final-A recovery metric is a threshold-crossing diagnostic, not a clean independent recall test: prediction continues to update online during the final A block. The combined feature can also be confused by the preceding context. State-only retrieved A rapidly because its cue is distinctive.
7. The oracle is an upper-bound comparator with access to the true context label; it is not a deployable memory mechanism.

## Limitations / next test
- Synthetic four-context environment, fixed response centres, Gaussian noise.
- No adaptive state-vs-trajectory gate was implemented in this run.
- Merge activation, false merge/split rates, long-term memory decay, and capacity pressure under more than four recurring contexts remain untested.
- The prototype distance thresholds scale directly with the known noise SD; this is an experimental convenience, not a learned uncertainty estimate.
- The dynamic split check repeatedly examines stored response samples; this is a simple diagnostic, not a principled statistical multimodality test.

## Decision
Keep state, trajectory, and response signatures as separable memory channels. Do not force their concatenation to be the universal retrieval representation. Preserve dynamic splitting as a candidate mechanism under noisy, multimodal responses, but do not adopt merge as validated. Next experiment should deliberately create a context that fragments and later reconverges, include more contexts than available slots, and measure false splits, false merges, and recovery under a genuinely adaptive channel gate.

## Reproducibility
- Python: NumPy, pandas, SciPy, scikit-learn.
- Seeds: 14000–14059 for each noise level.
- Raw seed-level output: omega_info_14_raw.csv.
- Aggregate output: omega_info_14_summary.csv.
- Paired comparisons: omega_info_14_paired_comparisons.csv.
