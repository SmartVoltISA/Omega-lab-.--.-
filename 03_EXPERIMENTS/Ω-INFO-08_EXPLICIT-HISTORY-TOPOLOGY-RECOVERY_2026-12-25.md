# Ω-INFO-08 — Explicit historical trace and topology recovery
Date: 2026-12-25
Status: MODEL EXPERIMENT / EXPLICIT-MEMORY MECHANISM TEST

## Research question
Can a damaged network recover its pre-damage topology from local activity alone, and how much does an explicit record of historical edges contribute?

## Model and protocol
- 24 phase oscillators; random undirected graph, edge probability 0.26.
- Kuramoto-like dynamics with coupling K=0.45 and periodic forcing F=0.06.
- Natural frequencies Normal(1.0, 0.20); initial phases Uniform(-pi, pi).
- RK4 integration, dt=0.04; 450 steps per phase.
- 30 independent seeds: 15000–15029.
- Remove 40% of original edges (rounded).
- Let the damaged network run; collect mean pairwise phase-coherence evidence cos(theta_i-theta_j) over the last 250 learning steps.
- Restore the original edge count using one of five methods:
  1. local_activity: rank missing candidate edges by activity evidence only;
  2. historical_trace: add a positive score to candidate edges recorded in the pre-damage adjacency matrix;
  3. shuffled_trace_control: same number of memory marks, but randomized edge identities;
  4. random_recovery: add random candidate edges;
  5. oracle_exact_restore: restore the original graph exactly (upper-bound reference).
- Every recovered graph has exactly the same edge count as its own original graph.
- All branches start from the same post-learning phase state for each seed.

## Primary metric
Edge overlap = number of recovered edges that were present in the original graph divided by the original edge count. This directly measures topology recovery. R (order parameter) is a secondary collective-dynamics metric, not a memory metric.

## Results (means over 30 seeds)
| Recovery method | Edge overlap | R |
|---|---:|---:|
| Historical trace | 0.9047 | 0.7581 |
| Local activity only | 0.6636 | 0.6813 |
| Shuffled trace control | 0.6520 | 0.7556 |
| Random recovery | 0.6559 | 0.8141 |
| Exact oracle restore | 1.0000 | 0.8109 |

Paired comparisons of edge overlap:
- Historical trace minus local activity: +0.2410; 95% CI [0.2131, 0.2689]; p=4.50e-17.
- Historical trace minus shuffled trace control: +0.2527; 95% CI [0.2280, 0.2774]; p=5.00e-19.
- Historical trace minus random recovery: +0.2488; 95% CI [0.2201, 0.2774]; p=3.89e-17.
- Local activity minus random recovery: +0.0077; 95% CI [-0.0067, 0.0221]; p=0.281.

The primary historical-vs-shuffled comparison remains far below 0.05 after a conservative Bonferroni correction for four planned comparisons (adjusted p approximately 2.0e-18).

## Interpretation
The explicit historical trace substantially improves recovery of the original edge identities compared with local activity, shuffled memory marks, and random recovery. The negative shuffled-trace control is important: merely having a memory array with the same number of marked pairs is insufficient; the correspondence between marks and the actual historical edges matters.

However, this is NOT evidence that the network autonomously remembers its history. The historical-trace condition is deliberately given the original adjacency matrix as an external memory record. The experiment demonstrates that an explicit, correctly aligned historical record can guide reconstruction under this rule. It does not demonstrate that the physical network stores this information internally or can infer missing edges without such a record.

R is not a reliable proxy for historical reconstruction here: random recovery has higher mean R than the historical-trace condition, despite much lower edge overlap. This separation is itself a useful result: collective synchrony and recovery of specific structure are distinct observables.

## Limitations
- Synthetic graph and oscillator model only; no physical-material experiment.
- Small network size (N=24), 30 seeds.
- The historical trace is an oracle-like explicit record of the full pre-damage adjacency; it is not a learned compressed memory.
- Activity score is a simple phase-coherence statistic; no optimization or tuning was performed on a held-out set.
- Further tests should vary damage fraction, memory corruption, trace decay, memory capacity, and network size; test partial/noisy historical records; and compare against degree-preserving and motif-preserving controls.

## Conclusion
Ω-INFO-08 supports a narrow model-level conclusion: correctly aligned explicit history information can materially improve reconstruction of a network's prior topology. Local dynamics alone did not recover the original edge identities better than chance-like controls in this setup. Autonomous structural memory remains unproven.

## Reproducibility
Script: omega_info_08.py
Raw rows: omega_info_08_results.csv (30 seeds x 5 conditions = 150 rows)
Summary: omega_info_08_summary.csv
Paired tests: omega_info_08_comparisons.csv
Dependencies: Python 3, NumPy, pandas, SciPy.
