# Ω-Education / Ω-AI — Experiment 001 addendum
## Stronger comparator: 3-nearest-neighbor

A further 1,000-episode evaluation was run on the same structured task family, with 32 training and 32 held-out inputs per episode.

- 3-nearest-neighbor, clean labels: **76.78%**.
- 3-nearest-neighbor, 10% label corruption: **73.12%**.
- Ω rule induction in the main report: **98.21%** and **95.89%**, respectively.

This reduces the weakness of comparing Ω only with a majority-label fallback. Ω still leads in this restricted benchmark. It remains a comparison against a simple nonparametric baseline, not a modern neural network.

The task family and limitations are unchanged: Ω searches a predefined library of 181 candidate Boolean rules, so this tests rule selection and transfer within a known hypothesis language, not open-ended concept invention.
