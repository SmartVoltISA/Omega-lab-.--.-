# Ω-Education / Ω-AI — Experiment 004
**Date:** 2026-12-30

## Question
Can a system transfer an extracted organizational mechanism from one representation to a substantially different representation?

## Design
- Domain A: ordered 8-bit binary vectors.
- Domain B: unordered token sets. Token identities are permuted independently in each trial.
- The underlying target functions depend only on the number of active components: threshold, parity, band, exact count, and edge-count.
- 25% of the 256 possible states are used for training; the remainder are held out.
- 300 independent seeds per task and noise condition.
- Noise conditions: 0% and 10% label flips in the training set.
- Comparators: 3-nearest-neighbour using Jaccard distance and training-label majority.
- Negative control: random labels, 300 seeds per noise condition.

## Ω learner
The learner searches a predefined candidate family: lower/upper count thresholds, exact counts, parity, and contiguous count bands. It selects the candidate with the highest training fit and applies that rule to the cardinality of the unordered token set.

**Important limitation:** the candidate family is supplied in advance. The experiment tests extraction and transfer of a count-based abstraction across representations; it does not test unrestricted invention of arbitrary mechanisms. The count/cardinality operation is also part of the learner's inductive bias.

## Results
Mean accuracy on held-out states:

| Training label noise | Ω | 3-NN Jaccard | Majority |
|---|---:|---:|---:|
| 0% | 98.89% | 66.45% | 73.01% |
| 10% | 98.71% | 63.12% | 73.10% |

Per-task results are in `summary.json`. Under 10% label noise, Ω remains strong on the tested task families. The edge-count family is harder: the majority baseline is competitive and exceeds Ω, so the overall result must not conceal task-level variation.

## Negative control
On random labels, all methods remain close to chance (about 50%). There is no meaningful Ω advantage on data without the tested structure.

## Interpretation
This is positive evidence for a narrow form of abstraction transfer: a count-based rule inferred from ordered binary vectors can be applied to unordered token sets, despite a random permutation of token identities.

It is **not** evidence that an AI has consciousness, general intelligence, or the ability to invent arbitrary new concepts. It is not a real-world cross-domain transfer test across unrelated sciences; both domains are encodings of the same latent 8-bit state.

## Reproducibility
`experiment_004.py` contains the standalone benchmark. `summary.json` contains aggregate results and paired-seed bootstrap intervals. Trial-level CSV files are included in the downloadable archive. The standalone script was run again; the structured-condition aggregate matched the original run.

## Next test
A stronger follow-up should use genuinely different task families and hide the shared latent representation. The learner should infer a reusable mechanism from one domain and transfer it to another without being explicitly told that set cardinality is the invariant. Include negative controls, held-out task families, and preregistered metrics.
