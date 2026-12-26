# Ω experiment: relation saturation and dynamic replacement

Date: 2026-12-26
Status: executed in Python; results below are outputs of the runs described here.

## Scope
Compare (A) the combinatorial limit imposed by the number of entities with (B) an independently imposed system capacity. Then test whether repeated-use reinforcement and decay/replacement produce a dynamic saturated structure.

## Model definition
- Undirected, unweighted-in-count, non-self relations; at most one relation per unordered pair.
- At each step one unordered pair is selected uniformly at random.
- If the relation exists, its strength increases by 0.08, capped at 1.0.
- Every existing relation decays by a factor of 0.998 per step.
- Relations below strength 0.015 are removed.
- A new relation starts at strength 0.10.
- If capacity is full, the weakest existing relation is replaced only if the new relation's initial strength exceeds the weakest relation's current strength.
- These are deliberately simple model assumptions, not claims about natural systems.

## Experiment 1: dynamic replacement at fixed size
- 30 entities; capacity 100; 5,000 steps per run; 50 seeds per policy.
- Policies compared: no replacement after capacity; random replacement; weakest-relation replacement.

| Policy | Mean relation strength | Mean replacements | Mean rejected candidates |
|---|---:|---:|---:|
| No replacement | 0.1010 | 0 | 3682.12 |
| Random replacement | 0.0984 | 3764.54 | 0 |
| Weakest replacement | 0.1320 | 3756.22 | 0 |

Separate ablation with weakest-relation replacement:

| Reinforcement | Mean final relation strength |
|---|---:|
| 0.00 | 0.0881 |
| 0.08 | 0.1320 |

Interpretation: in this implementation, weakest-relation replacement yields a higher mean strength than random replacement, and reinforcement increases the mean strength. This does not establish that natural systems use this rule; the replacement rule is explicitly programmed.

## Experiment 2: vary entity count and capacity independently
- 5 conditions; 50 seeds per condition; 5,000 steps per run.
- Parameters as in Model definition.

| Entities N | Capacity K | Mean final relations | Mean relations over last 500 steps | Mean strength over last 500 steps | Mean degree SD | Mean isolated entities | Mean replacements |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 100 | 45.00 | 45.00 | 0.8034 | 0.0000 | 0.00 | 0.00 |
| 30 | 50 | 50.00 | 50.00 | 0.1336 | 1.6289 | 0.58 | 4380.66 |
| 30 | 100 | 100.00 | 100.00 | 0.1319 | 2.1744 | 0.00 | 3756.22 |
| 30 | 200 | 200.00 | 200.00 | 0.1263 | 2.5495 | 0.00 | 2551.68 |
| 50 | 100 | 100.00 | 100.00 | 0.1030 | 1.8348 | 0.56 | 4498.06 |

## Observations
1. For N=10 there are only 10*9/2=45 possible unordered non-self pairs. A capacity of 100 cannot be filled; the graph reaches all 45 possible relations.
2. At N=30, changing K from 50 to 100 to 200 changes the final relation count to exactly that capacity in these runs.
3. At fixed K=100, increasing N from 30 to 50 does not increase the relation count; it remains 100. Mean degree per entity falls as N grows.
4. In the K=50, N=30 and K=100, N=50 conditions, some entities are isolated in the final graph on average (0.58 and 0.56 respectively). Thus a fixed global capacity does not guarantee coverage of all entities.
5. The model therefore demonstrates two distinct ceilings: a combinatorial ceiling N(N-1)/2 and an imposed system capacity K. The realized ceiling is at most min(K, N(N-1)/2).

## Limits and next test
- Random pair selection, global decay, fixed initial strength, and weakest-edge replacement are modeling choices.
- This model has no spatial constraints, no node-specific resource budget, no relation types, and no external environment.
- Mean strength is not a universal measure of structural quality.
- Next useful test: introduce a per-entity degree/resource limit or local competition and compare it with the global capacity model. Keep the same seeds and metrics for direct comparison.

## Reproducibility
Script: `03_EXPERIMENTS/RELATION_SATURATION/omega_relation_saturation_v2.py`.
Run with Python, NumPy, and pandas. The script uses seeds 0..49 for each condition and writes per-run and summary CSV files.
Important: the code and result tables are archived; the CSV outputs are generated when the script is run. No claim is made that the CSV files themselves are committed in this archive.

## Conclusion
Within this toy model, the maximum observed relation count is bounded by the smaller of the combinatorial pair count and the imposed capacity. At fixed capacity, adding entities dilutes the average number of relations per entity and can leave some entities isolated. This is a result about this model, not yet a general law of nature.