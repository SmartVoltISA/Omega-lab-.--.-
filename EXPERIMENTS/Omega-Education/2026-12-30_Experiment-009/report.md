# Ω-Education — Experiment 009
## Controlled model revision after contradictory feedback

**Date:** 2026-12-30  
**Status:** completed synthetic experiment  
**Repetitions:** 100 independent seeds per condition; 400 trials total  
**Purpose:** test whether a model can revise a narrow decision parameter after target feedback, validate the proposed revision on separate feedback, preserve the rest of the model, and retain the previous version when evidence is insufficient.

## Hypothesis

A controlled revision policy that proposes a target-specific threshold from one feedback subset and accepts it only when a separate validation subset improves accuracy by at least 10 percentage points will retain the source model when the target rule is unchanged, improve transfer when the target rule changes, and avoid systematic improvement claims on random-label data.

This is a narrow synthetic test of versioned threshold revision, not a test of general intelligence or real-world learning.

## Design

A synthetic example has 12 latent binary components. Observable channels are scaled, offset, and noisy. The learner receives a scalar score (mean normalized channel value). The source decision rule is a threshold of 0.60. The source model learns its threshold from 400 labeled source examples.

For each seed and condition, target data consist of 80 labeled audit examples and 500 held-out test examples. The audit is split: first 40 examples fit a proposed target threshold; second 40 independently validate it.

The controlled revision is accepted only if validation accuracy is at least 0.10 higher than the old source threshold. Otherwise the old threshold is retained. The encoder/feature representation is held fixed; only the decision threshold can change. The previous threshold is retained in the raw trial record.

Compared methods:
- **static:** keep the source threshold;
- **naive_update:** fit a threshold on all 80 audit examples without a separate acceptance gate;
- **controlled_revision:** fit on 40, validate on 40, accept only at +10 percentage points.

Conditions:
1. `shared_rule`: target threshold remains 0.60;
2. `changed_low`: target threshold changes to 0.35;
3. `changed_high`: target threshold changes to 0.80;
4. `random_labels`: target labels are randomized independently of inputs.

All conditions include 3% label noise except that random-label condition replaces labels with independent random binary values. Each condition uses 100 deterministic independent seeds.

## Results

Mean held-out accuracy:

| Condition | Static | Naive update | Controlled revision | Revision accepted |
|---|---:|---:|---:|---:|
| Shared rule | 88.87% | 87.97% | 88.87% | 0% |
| Changed rule 0.35 | 38.58% | 88.04% | 87.42% | 100% |
| Changed rule 0.80 | 81.95% | 94.85% | 90.70% | 68% |
| Random labels | 50.33% | 50.04% | 50.25% | 13% |

Balanced accuracy for controlled revision:
- shared rule: 80.67%;
- changed rule 0.35: 76.95%;
- changed rule 0.80: 65.52%;
- random labels: 50.13%.

Paired bootstrap 95% intervals (5,000 resamples of the 100 seed-level paired differences), controlled revision minus static:
- shared rule: 0.00 percentage points [0.00, 0.00];
- changed rule 0.35: +48.84 pp [+47.98, +49.70];
- changed rule 0.80: +8.74 pp [+7.43, +10.07];
- random labels: -0.07 pp [-0.35, +0.16].

## Interpretation

1. **Preservation under unchanged conditions:** the acceptance gate rejected all proposed updates in the shared-rule condition. The controlled model retained the old model's predictions. Naive updating slightly reduced accuracy.
2. **Useful correction after a large rule change:** when the threshold moved from 0.60 to 0.35, controlled revision accepted every proposal and raised accuracy from 38.58% to 87.42%.
3. **Partial correction under the high-threshold change:** controlled revision improved ordinary accuracy, but was weaker than naive updating. Balanced accuracy remained low (65.52%), showing that ordinary accuracy alone hides class-imbalance effects. The system should report both.
4. **Random-label negative control:** the gate accepted 13% of random-label proposals, but neither update method exceeded chance on the held-out set. The gate is not a perfect detector of meaningless feedback; it can still overfit a small audit sample.
5. **Locality of revision:** the experiment changes only the decision threshold and retains the encoder. It demonstrates a controlled parameter update, not autonomous diagnosis of arbitrary model failures.

## What this supports for SPACE

A candidate architecture can preserve model versions and separate proposal of a change, independent validation, acceptance/rejection, provenance of feedback, and rollback to the previous version.

A practical implementation should also track class balance, calibration, uncertainty, sample size, and the possibility that feedback sources are correlated. The acceptance gate must be tested against stronger adversarial and distribution-shift controls before production use.

## Limitations

- Synthetic data with a known, simple latent structure.
- The scalar score and feature normalization are supplied by the experiment setup; the learner does not discover arbitrary representations.
- Only one threshold parameter is revised.
- The audit set is small (40 fit + 40 validation examples).
- The 10-point acceptance threshold is fixed for this experiment and is not universally optimal.
- The changed-high condition exposes a serious weakness: accuracy can improve while balanced accuracy remains poor.
- No claim is made about human learning, biological adaptation, AGI, consciousness, or real-world deployment.

## Reproducibility

Run `python experiment_009.py`. Requires NumPy and pandas. The script writes `raw_trials.csv` and `summary.csv` next to itself. It uses deterministic seed offsets and records each seed, threshold, validation score, acceptance decision, and test metric.

**Conclusion:** the experiment supports a limited mechanism for controlled revision: preserve the old model, propose a local change, validate separately, and accept or reject with recorded evidence. It also shows that this gate is imperfect and must not be treated as proof that the revised model is correct.
