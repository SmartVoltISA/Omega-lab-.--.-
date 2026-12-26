# Ω Experiment 19 — Feedback, resource boundary, and damage tolerance
Date: 2026-12-26

## Research question
How do feedback strength (α), available edge resource (M), and damage severity interact? Two perturbation types are kept separate:
1. topology damage with edge count restored to its original M;
2. permanent resource loss, where deleted edges are not replaced.

## Protocol actually executed
- N=60 nodes; undirected simple graph; local degree cap=4.
- Feedback α = {0, 0.5, 1, 1.5, 2, 3}.
- Resource M = {48, 72, 96, 108} edges.
- 3 independent seeds per (α,M): 72 baseline runs.
- Baseline: 1,500 successful rewirings per run = 108,000 operations.
- Damage fractions: 0%, 10%, 30%, 50%.
- Two damage modes per condition: topology_fixed_resource and permanent_resource_loss.
- 576 recovery runs, 500 successful rewirings each = 288,000 operations.
- Total: 648 runs and 396,000 successful rewiring operations.
- Every run retained N=60 and degree cap<=4. Baseline edge counts matched M. The topology-fixed mode restored M; the permanent-loss mode retained the reduced edge count.
- All 72 baseline runs and 576 recovery runs completed their requested successful operation counts.

## Regime criterion fixed before analysis
A graph is classified in the target regime only when all four conditions hold:
- exactly one connected component;
- zero isolated nodes;
- degree Gini <= 0.15;
- algebraic connectivity λ₂ >= 0.05.

This is an operational criterion for this experiment, not a universal definition of stability.

## Baseline results
Means over 3 seeds:

| α | M=48 Gini / components | M=72 Gini / components | M=96 Gini / components | M=108 Gini / components |
|---:|---:|---:|---:|---:|
| 0.0 | .481 / 20.00 | .301 / 7.33 | .164 / 2.67 | .086 / 1.33 |
| 0.5 | .392 / 14.33 | .286 / 6.00 | .157 / 1.67 | .076 / 1.00 |
| 1.0 | .345 / 14.33 | .242 / 4.00 | .120 / 1.00 | .076 / 1.00 |
| 1.5 | .308 / 13.00 | .180 / 1.67 | .126 / 1.33 | .077 / 1.00 |
| 2.0 | .268 / 13.00 | .178 / 1.67 | .108 / 1.00 | .074 / 1.00 |
| 3.0 | .225 / 12.67 | .145 / 1.33 | .087 / 1.00 | .068 / 1.00 |

Target-regime endpoint fraction:
- M=48: 0% for every α.
- M=72: only α=2 reached 1/3; other α values 0%.
- M=96: α=1 reached 100%, α=1.5 reached 2/3, α=2 and α=3 reached 100%; α=0 and 0.5 reached 0%.
- M=108: α=0 reached 2/3; α>=0.5 reached 100%.

## Topology damage with resource restored
Fraction of recovery runs in the target regime after 500 successful rewirings:
- M=48: 0% for every α and damage level.
- M=72: regime attainment was rare and seed-sensitive; only isolated successes occurred at α=2 or 3.
- M=96: α>=1.5 reached 100% for all four damage levels; α=1 reached 67–100%; α=0.5 ranged from 0–100% and α=0 remained at 0%.
- M=108: almost all α/damage combinations reached the regime; exceptions were individual seeds at α=0 and α=1.

The results indicate that with adequate resource, stronger feedback improves the chance of returning to the target statistical regime after topology disruption. This is not exact restoration of the original edge set.

## Permanent resource loss
At 30% permanent edge loss, no tested condition reached the target regime except α=3, M=108, where 1 of 3 seeds did. At 50% permanent loss, none of the tested conditions reached the target regime.

At 10% permanent loss:
- M=108 with α>=1.5: 100% of runs reached the regime.
- M=96 with α=2 or 3: 100%; α=1.5: 33%.
- Lower resource levels generally failed the full regime criterion.

The mechanism cannot compensate indefinitely for missing edges. Feedback can redistribute available relationships, but it cannot create the missing resource under this rule.

## Main conclusions
1. Resource availability is a strong boundary condition. M=48 did not support the defined connected, low-inequality regime in this short protocol, even at α=3.
2. M=96–108 supported the regime for sufficiently strong feedback, while M=72 was transitional and highly sensitive to α and seed.
3. Increasing α reduced degree inequality and generally improved connectivity in this tested model.
4. Topology damage with resource restored was much easier to recover from than permanent resource loss.
5. At 50% permanent resource loss, no tested run recovered the defined regime within 500 successful rewirings.

## Limitations
- Only 3 seeds per condition: exploratory evidence, not a robust estimate of probabilities.
- Baseline and recovery horizons are short (1,500 and 500 successful rewirings).
- The operational regime thresholds affect classification; threshold sensitivity remains to be tested.
- M is total edge count; all nodes remain present, including isolated nodes.
- The result is specific to this graph model, rewiring rule, N, degree cap, α and M ranges. It does not establish a law of nature.
- The 50% resource-loss result is bounded by the tested horizon; it does not prove recovery is impossible at all times.

## Next test
Increase seeds to at least 20 near the apparent transition (M=72/96; α=1–2), extend recovery to 5,000–20,000 operations, and map threshold sensitivity. Test resource replenishment as a separate controlled input rather than mixing it with topology repair.
