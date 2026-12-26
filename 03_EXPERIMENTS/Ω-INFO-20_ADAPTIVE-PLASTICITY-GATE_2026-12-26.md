# Ω-INFO-20 — Adaptive Gate Between Fast and Slow Plasticity
**Date:** 2026-12-26
**Execution:** successful Python run; 900 independent seed/noise/method streams; 45,900 measurement rows.

## Question
Can an error-driven gate select between fast adaptation and slow structural consolidation, outperforming fixed dual plasticity and single-timescale controls?

## Design
- 12 nodes, 66 possible pairwise links; four evaluation contexts A/B/C/D, each represented by four groups of three nodes.
- Training sequence A → B → C, 180 observations per context; 240-step no-input interval; then A returns for 180 observations.
- Noise levels 0.05, 0.15, 0.30; 60 paired seeds per noise (20100–20159).
- Methods: fast-only, slow-only, fixed dual (fast + slow), adaptive gate, shuffled slow negative control.
- Fast: eta=0.12, decay=0.045. Slow: eta=0.0035, decay=0.00035.
- Adaptive gate monitors an EMA of mean absolute pairwise prediction error against slow weights. Threshold 0.30 with hysteresis 0.10. When open, fast updates; slow continues consolidating.
- A link is counted active at weight >=0.20. Evaluation labels are not supplied to the learner.

## Results at noise 0.15, A return
Mean precision / recall / active edge count:

| Method | 10 steps | 45 steps | 90 steps | 180 steps |
|---|---:|---:|---:|---:|
| Fast | .642 / .511 / 12.7 | .502 / .714 / 20.3 | .546 / .724 / 20.1 | .585 / .692 / 17.7 |
| Slow | .405 / .250 / 8.0 | .537 / .300 / 7.2 | .789 / .618 / 9.9 | .940 / .982 / 12.7 |
| Fixed dual | .246 / .946 / 47.8 | .222 / .993 / 55.5 | .221 / .999 / 55.7 | .232 / 1.000 / 53.7 |
| Adaptive | .246 / .946 / 47.8 | .222 / .993 / 55.5 | .221 / .999 / 55.7 | .232 / 1.000 / 53.7 |
| Shuffled | .025 / .003 / 0.1 | .044 / .007 / 0.3 | .068 / .019 / 0.8 | .097 / .043 / 2.6 |

## Critical result: adaptive gate failed to add value
The adaptive method reproduced the fixed-dual output exactly during the A-return measurements. The gate became active and remained active through the later phases. At noise 0.15, the gate was on in 100% of streams at the return checkpoints; mean gate-on time reached 574.25 steps by the end of A return. Thus the controller did not meaningfully select between modes; it effectively collapsed into fixed dual plasticity.

The fixed-dual/adaptive system had high recall but very low precision: it activated roughly 48–56 edges to capture 12 target edges. It overgeneralized and retained too much unrelated structure. Slow-only eventually became highly precise and complete after 180 return steps, but slowly. Fast-only was quicker but less complete and less precise.

Paired comparisons were computed on matched seeds. Adaptive vs fixed dual has zero paired difference at the reported checkpoints, so a t-test confidence interval is undefined; this is not evidence of superiority.

## Interpretation
This run does **not** validate adaptive control. It identifies a controller defect: a global prediction-error threshold with this slow reference and parameterization stays open after context changes. Simply adding a gate is insufficient; the gate needs calibrated novelty, reliable closure, and explicit tests for false activation and missed shifts.

## Limitations
1. Hand-designed synthetic environments and fixed 12-node population.
2. The same node set is reused; only pairwise weights change.
3. The gate's prediction error is a simple mean absolute pairwise residual, not a learned predictive model.
4. Parameters were not optimized on a held-out validation set; this is a diagnostic experiment, not a benchmark.
5. No evidence here for biological memory, general intelligence, or physical law.

## Decision
**Do not promote the adaptive gate to the Ω/SPACE architecture.** Keep fast and slow plasticity as separate candidate mechanisms. The next experiment should calibrate the gate on separate calibration streams, freeze thresholds, and test on unseen context sequences. Add false-positive, false-negative, and closure-latency metrics.
