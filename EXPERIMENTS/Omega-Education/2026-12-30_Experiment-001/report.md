# Ω-Education / Ω-AI — Experiment 001
## Rule induction versus answer memorization on unseen states

**Date:** 2026-12-30  
**Status:** Completed synthetic computational experiment  
**Scope:** Toy benchmark only; not a test of human learning, general intelligence, consciousness, or real-world AI systems.

## Research question

When two systems receive the same examples, does a system that searches for a compact rule and applies it to unseen inputs generalize better than a system that stores answers and falls back to the most common label for unseen inputs?

## Design

- Input space: all 64 binary vectors of length 6.
- Per episode: 32 training examples and 32 held-out test examples.
- Structured task family: 181 unique Boolean truth tables generated from parity, conjunction, disjunction over nonempty feature subsets, and global threshold rules.
- System A (answer-memory baseline): stores observed input/answer pairs. Since held-out inputs are distinct, it uses the majority training label for unseen inputs.
- System B (Ω rule-induction): searches the 181-rule hypothesis library, minimizes training errors, and breaks ties by lower description-cost and deterministic name order; applies the selected rule to held-out inputs.
- Episodes: 1,000 per condition, deterministic seeds.
- Conditions: clean training labels; 10% independent label corruption.
- Negative control: 1,000 tasks with random Boolean labels over the 64 inputs, evaluated with majority, nearest-neighbor, and Ω rule-search systems.

## Results

| Condition | Answer-memory baseline | Ω rule induction | Difference |
|---|---:|---:|---:|
| Structured rules, no label noise | 72.36% | 98.21% | +25.85 percentage points |
| Structured rules, 10% label noise | 72.81% | 95.89% | +23.08 percentage points |
| Random-label negative control | 50.37% majority | 50.36% Ω | -0.01 percentage points |

For the structured tasks, approximate 95% confidence intervals for mean accuracy:
- Clean baseline: 71.01–73.70%; Ω: 97.92–98.49%.
- 10% noise baseline: 71.50–74.12%; Ω: 95.39–96.40%.

Ω selected the exact generating truth table in 83.6% of clean episodes and 69.5% of noisy episodes. In some remaining episodes, the selected rule differed on training-unobserved combinations but still made highly accurate held-out predictions.

Random-label negative control:
- Majority: 50.37%.
- 1-nearest-neighbor: 50.41%.
- Ω rule search: 50.36%.

## Interpretation

Within this deliberately restricted task family, explicit rule induction substantially outperformed answer memorization on unseen inputs, including when 10% of training labels were corrupted. The random-label negative control is important: the rule-search system did not gain an advantage when there was no compact rule family to recover.

This supports a narrow engineering claim: **when tasks contain reusable regularities represented in the learner's hypothesis language, searching for a compact explanatory rule can improve transfer to unseen cases compared with storing examples alone.**

## Limitations and possible confounds

1. The Ω system was given a predefined library of 181 candidate rules. This is an inductive bias and a source of prior structure; the result does not show that the system can invent arbitrary new concepts.
2. The baseline is intentionally an answer-memory system, not a modern neural network or a strong general-purpose learner. It falls back to the majority label on every unseen input.
3. The task space is tiny and fully enumerable (64 states). Results do not establish transfer to natural language, physical systems, human learning, or real AI agents.
4. The noisy condition tests robustness to random label corruption, not sophisticated adversarial errors or correlated sources.
5. Exact-rule recovery is lower than held-out accuracy because multiple candidate rules can agree on the observed examples and much of the test set.
6. Confidence intervals quantify episode-to-episode variability within this synthetic benchmark, not uncertainty about external validity.

## Conclusion

**Result: positive, but narrow.** The experiment demonstrates a measurable advantage for explicit rule induction over answer-only memorization on structured unseen cases. It does not establish a universal learning mechanism. The next experiment should broaden the hypothesis language and test whether the learner can discover useful intermediate representations rather than selecting only from a hand-written rule library.

## Reproduction

Run:

```bash
python experiment_001.py
```

The script prints aggregate results and the negative-control results. It uses fixed seeds for deterministic reproduction.
