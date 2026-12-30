# Ω-Education / Ω-AI — Experiment 005
**Date:** 2026-12-30

## Research question
Can a mechanism inferred in one synthetic domain transfer to other domains with different surface encodings, and can the system detect when the shared mechanism no longer applies?

## Design
Source domain: circuit. Target domains: signal and graph. Each example contains 12 latent binary components. Surface observations differ and include nuisance dimensions. Domain-specific sensor calibration maps observations to active/inactive components.

Main condition: output 1 when the fraction of active components is at least 0.60.
Each trial: 120 source examples, 8 target examples, 400 independent target test examples. There are 300 seeds per target/noise condition, with 0%, 5%, and 10% training-label noise.

Transfer estimates the threshold on the source domain and applies it to the normalized active fraction in the target. Baselines estimate the threshold from only 8 target examples or predict the target training majority.

## Results: shared rule
| Target | Training noise | Transfer | Target-only | Majority |
|---|---:|---:|---:|---:|
| Signal | 0% | 100.00% | 100.00% | 74.49% |
| Signal | 5% | 100.00% | 99.32% | 73.07% |
| Signal | 10% | 100.00% | 97.70% | 72.37% |
| Graph | 0% | 100.00% | 100.00% | 75.56% |
| Graph | 5% | 100.00% | 99.06% | 75.50% |
| Graph | 10% | 100.00% | 97.50% | 72.94% |

## Changed-rule controls
When the target threshold differs from the source:
- Signal threshold 0.35: transfer 38.95%, target-only 93.86%, majority 81.31%.
- Graph threshold 0.80: transfer 81.86%, target-only 92.35%, majority 97.67%.

Blind transfer can fail when the target rule changes. A robust system must test validity rather than assume transfer is appropriate.

## Interpretation and limitations
This demonstrates a narrow, controlled form of transfer: a threshold over normalized active-component fraction can be carried between circuit-like, signal-like, and graph-like encodings when the same latent rule is shared.

However, the common latent structure and domain-specific sensor calibration are known to the learner. All three domains are different encodings of the same 12-bit latent system. This is not evidence of transfer between real-world scientific disciplines, unrestricted concept discovery, general intelligence, or consciousness. The 100% transfer result is partly a consequence of the deliberately shared threshold and informative source training data.

The key finding is the changed-rule control: transfer must include validity checks, uncertainty estimates, and a mechanism to abstain or recalibrate.

## Reproducibility
The standalone generator/evaluator is in experiment_005.py. It was rerun from the saved source; aggregate results matched. summary.json contains aggregates and raw_trials.csv contains all trial-level records.

## Next experiment
Hide domain-specific calibration and the shared latent variable. Give the system raw observations only. Require it to infer candidate invariants, test them on held-out examples, compare competing explanations, and decide whether transfer is justified. Include mechanism rejection when evidence is insufficient.
