# Ω-Education / Ω-AI — Experiment 006
**Date:** 2026-12-30

## Question
Can a learner discover relevant raw features without being given sensor calibration or cross-domain feature correspondence, then transfer a rule learned in one synthetic domain to another?

## Design
Three synthetic domains share a latent task but have different raw encodings:
- circuit: 12 relevant noisy continuous channels plus 6 nuisance channels;
- signal: different offset, scale, noise, nuisance distribution, and random permutation of all 18 columns;
- graph: another offset, scale, noise and nuisance distribution, plus an independent random permutation.

The target is 1 when at least 60% of the 12 latent components are active. The learner is not given latent states, relevant column identities, calibration values, or cross-domain column correspondence.

Each trial uses 300 labeled source examples, 300 unlabeled target adaptation examples, 8 labeled target examples for the local baseline, and 500 held-out target test examples. There are 120 independent seeds per condition. Training label noise is 0%, 5%, or 10%. Changed-rule controls change the target threshold to 0.35 (signal) or 0.80 (graph), while the source remains 0.60.

## Learner
1. Compare one-cluster and best two-cluster 1D splits for each raw feature using reduction in within-cluster sum of squares.
2. Select the 12 features with strongest two-cluster structure.
3. Infer low/high states by the best 1D split; treat the higher cluster as active.
4. Convert selected channels to an active fraction.
5. Learn a decision threshold from labeled source examples.
6. Independently discover target features and apply the source threshold to the target active fraction.

This learner has explicit inductive biases: relevant channels tend to be bimodal, higher-valued mode means active, and there are 12 relevant channels. Feature identities and calibration are hidden, but the learner is not assumption-free.

## Results
Mean held-out accuracy (120 trials per condition):

| Target | Noise | Rule | Transfer | Target-local | Majority |
|---|---:|---|---:|---:|---:|
| Signal | 0% | Shared | 82.50% | 81.36% | 76.45% |
| Signal | 5% | Shared | 82.07% | 80.34% | 78.20% |
| Signal | 10% | Shared | 82.13% | 79.30% | 72.27% |
| Graph | 0% | Shared | 82.64% | 81.39% | 76.45% |
| Graph | 5% | Shared | 82.15% | 80.73% | 78.20% |
| Graph | 10% | Shared | 82.25% | 79.27% | 72.27% |
| Signal | 5% | Changed | 38.38% | 76.27% | 79.68% |
| Graph | 5% | Changed | 82.05% | 91.62% | 98.07% |

## Interpretation
The learner discovers candidate channels from raw observations despite hidden feature identities, unknown calibration, and independent target-column permutations. It transfers a source-learned threshold to a new encoding with about 82% accuracy.

Changed-rule controls show a serious failure mode: blind transfer can be badly wrong when the target rule changes. A robust system needs transfer-validity checks, uncertainty estimates, and abstention/recalibration.

## Limitations
All domains are synthetic encodings of the same latent 12-component process. The learner is told the number of relevant features (12), assumes bimodal channels and assumes higher values mean active. The task family is designed by the experimenter. This does not establish general intelligence, consciousness, or unrestricted concept invention. Real-world transfer between electrical, signal, and graph domains remains untested.

## Reproducibility
The standalone script was run separately after authoring; its aggregate values matched summary.json. raw_trials.csv contains all 960 trial rows. summary.json contains aggregates.