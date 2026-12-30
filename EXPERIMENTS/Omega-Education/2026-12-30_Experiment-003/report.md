# Ω-Education / Ω-AI — Experiment 003

**Title:** Compositional transfer from learned primitives to a new task  
**Date:** 2026-12-30  
**Status:** Executed synthetic benchmark; exploratory result, not a general AI capability claim.

## Question
Can a system that learns reusable primitive relations from source tasks and composes them solve a new target task from a small number of examples better than simple example-based baselines?

## Design
- Input space: all 64 binary vectors of length 6.
- Source library: 5 randomly selected non-constant two-input Boolean functions (out of 14 possible non-constant truth tables).
- Each primitive truth-table entry is observed 3 times, independently corrupted with probability 0.15; majority vote estimates the primitive.
- Target task: two source primitives applied to two selected variable pairs, with their outputs combined by AND, OR, or XOR.
- Target training set: 12 randomly selected inputs; test set: remaining 52 inputs.
- Repetitions: 40 independent seeds.
- Ω synthesis searches 16,875 candidate compositions, selecting the candidate with the fewest target-training errors.
- Baselines: 3-nearest-neighbour (Hamming distance) and training-label majority.
- Null control: independently random target labels on the 64 inputs, 40 independent seeds, same search procedure and baselines.

## Results

| Method | Mean test accuracy |
|---|---:|
| Ω primitive-library synthesis | 80.82% |
| 3-nearest-neighbour | 76.20% |
| Majority | 67.55% |

Paired bootstrap 95% interval for Ω minus 3-NN: [-2.12, 10.77] percentage points. This interval includes zero, so the advantage over 3-NN is not established in this run.

Paired bootstrap 95% interval for Ω minus majority: [5.91, 20.87] percentage points.

Mean Ω training-set errors: 0.025. Mean candidates searched: 16,875.

### Random-target null control

| Method | Mean test accuracy |
|---|---:|
| Ω synthesis | 49.18% |
| 3-nearest-neighbour | 49.52% |
| Majority | 50.38% |

## Interpretation
The compositional learner transfers learned two-input primitives into a new two-stage target composition. In this benchmark it exceeds majority prediction, and its point estimate exceeds 3-NN. However, the paired confidence interval versus 3-NN includes zero. Therefore this experiment does **not** establish a reliable advantage over the stronger baseline.

The result is constrained by construction: target tasks are generated from the same small grammar the learner searches. The system is not inventing arbitrary new primitives; it is learning noisy truth tables and composing them within a predefined grammar. This is a controlled test of compositional transfer, not evidence of general reasoning, consciousness, or autonomous scientific discovery.

## Next test
Use a held-out composition grammar or a different target family not used by the synthesis procedure; compare against a grammar-matched baseline, increase seeds, and preregister the search space and evaluation before running. Also test whether learned primitives remain useful when variable roles and input encoding change.
