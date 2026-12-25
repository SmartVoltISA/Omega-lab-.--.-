# Ω-INFO-02 — Reproducible spectral-compatibility / co-adaptation toy model

- Date: 2026-12-25
- Status: **COMPUTATIONAL OBSERVATION — TOY MODEL ONLY**
- Code: `03_EXPERIMENTS/omega_info_02.py`
- Raw outputs: generated locally by running the script as `omega_info_02_main_raw.csv` and `omega_info_02_adaptation_raw.csv`; raw CSV files are not committed in this snapshot.
- Repetitions: 30 independent seeds per condition
- Random generator: NumPy `default_rng`
- This model is an abstract network process, not a simulation of atoms, quantum fields, or real material spectra.

## Question

Does co-adaptation of node states and links produce more robust large-scale organization than fixed node states, after controlling the expected interaction rate?

## Models

- B: fixed node-state vectors; link probability depends on pairwise compatibility.
- C: same as B, but interacting node-state vectors move toward one another by an adaptation coefficient.
- N0: negative control with compatibility disabled and its mean interaction factor matched to the random-vector expectation (0.625).
- Link weight increases by 0.15 on a successful interaction, decays by 0.1% per step, and links below 0.05 are removed.
- Main sweep: 40 nodes, 4-dimensional unit vectors, 90 steps, 35 pair attempts per step; p0 ∈ {0.008, 0.015, 0.025, 0.040}; 30 seeds (5000–5029) per condition.
- After the formation phase, 20% of links are randomly removed; recovery runs for 45 further steps.
- Largest component counts links whose weight exceeds 0.05.

## Main results

Mean values across 30 seeds; largest-component values are fractions of all nodes.

| p0 | Model | Largest before damage | After damage | After recovery | Active links before damage |
|---:|:---:|---:|---:|---:|---:|
| 0.008 | B | 0.194 | 0.143 | 0.263 | 15.167 |
| 0.008 | C | 0.195 | 0.142 | 0.268 | 15.167 |
| 0.008 | N0 | 0.194 | 0.157 | 0.281 | 14.900 |
| 0.015 | B | 0.495 | 0.329 | 0.748 | 27.833 |
| 0.015 | C | 0.497 | 0.342 | 0.745 | 27.900 |
| 0.015 | N0 | 0.507 | 0.369 | 0.744 | 27.700 |
| 0.025 | B | 0.842 | 0.731 | 0.948 | 45.500 |
| 0.025 | C | 0.853 | 0.732 | 0.949 | 45.433 |
| 0.025 | N0 | 0.855 | 0.737 | 0.959 | 45.400 |
| 0.040 | B | 0.977 | 0.947 | 0.991 | 72.767 |
| 0.040 | C | 0.975 | 0.947 | 0.994 | 72.433 |
| 0.040 | N0 | 0.980 | 0.942 | 0.993 | 73.300 |

## Adaptation sweep

- Fixed p0 = 0.025; 40 nodes; 4 dimensions; 120 steps; 45 pair attempts per step.
- 30 seeds (9000–9029) per adaptation coefficient.
- 20% of links removed after formation.
- Cosine similarity is used as a dimensionless proxy for state alignment, not as a physical frequency measurement.

| Adaptation | Mean active links after damage | Largest component before damage | Largest after damage | Mean cosine on linked pairs | Mean cosine on sampled random pairs |
|---:|---:|---:|---:|---:|---:|
| 0.00 | 61.933 | 0.974 | 0.953 | 0.140 | 0.000 |
| 0.02 | 61.900 | 0.973 | 0.952 | 0.172 | 0.004 |
| 0.08 | 61.900 | 0.974 | 0.957 | 0.277 | 0.017 |
| 0.20 | 62.767 | 0.972 | 0.945 | 0.492 | 0.075 |
| 0.50 | 66.133 | 0.977 | 0.958 | 0.643 | 0.325 |

## Interpretation — limited to this model

1. Under rate-matched controls, B, C, and N0 have very similar connectivity and damage/recovery outcomes in the main sweep.
2. Co-adaptation strongly increases alignment of state vectors among linked nodes in the adaptation sweep.
3. This increase in alignment does **not** produce a clear corresponding improvement in largest-component size or resilience in the tested parameter range.
4. Thus, the simple co-adaptation rule changes internal state organization, but does not yet demonstrate emergence of a more robust collective structure.
5. The negative control performs similarly to B/C on coarse graph metrics. This means the present metrics do not establish that spectral compatibility is the cause of organization.

## Important limitations

- The vector coordinates are abstract state variables, not measured frequencies or spectra.
- The model has no physical units, quantum states, interaction Hamiltonian, or realistic energy accounting.
- The update rule is symmetric averaging, chosen as a simple toy mechanism.
- Random link deletion is only one damage model.
- The main experiment and adaptation sweep are separate protocols; do not compare their raw values as if they were one continuous run.
- The numerical results are conditional on this implementation and parameter range.

## Decision

**No confirmation** of the broad Ω hypothesis that co-adaptation necessarily creates more stable matter-like structures.

**Narrow observation:** co-adaptation can increase similarity/alignment of interacting node states while leaving coarse network connectivity almost unchanged.

## Next experiment

Ω-INFO-03 should test whether a formed cluster develops a stable *collective response* that is not reducible to the sum of independent node responses. Preregister:
- an explicit external probe applied at multiple frequencies (or abstract channels);
- aggregate input-output response of the cluster;
- matched isolated-node baseline;
- cluster perturbation and dissolution controls;
- conservation/accounting rules appropriate to the chosen toy dynamics;
- negative controls with shuffled channel labels and non-adaptive nodes.

Do not call a cluster a new effective element until it shows a repeatable, stable aggregate response over a defined range of probes.
