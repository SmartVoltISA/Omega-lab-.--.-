# Ω Experiment 23 — Topology recovery versus permanent resource loss
Date: 2026-12-26

## Research question
Distinguish recovery after a topology disturbance at fixed edge count from adaptation after permanent loss of edges.

## Protocol
- Undirected simple graph: N=60, maximum degree CAP=4.
- Resource levels M={84,90}; feedback alpha={1.8,2.0}.
- 10 independent seeds per (M, alpha) condition.
- Each baseline evolved for 20,000 successful rewires.
- Three perturbation branches from each baseline:
  1. topology_fixed_resource: remove 20% of edges and randomly refill the same number of legal edges, preserving M;
  2. permanent_resource_loss 10%: remove 10% of edges and do not refill;
  3. permanent_resource_loss 30%: remove 30% of edges and do not refill.
- Each branch underwent 5,000 successful recovery rewires; state sampled every 250 successful rewires.
- 4 conditions × 10 seeds × 3 branches = 120 recovery trajectories.
- Baselines: 800,000 successful rewires. Recovery: 600,000. Total: 1,400,000 successful rewires.
- Raw records: 2,520 rows (120 perturbation-start states plus 2,400 recovery checkpoints).
- Regime criterion: one connected component, zero isolated nodes, Gini<=0.15, lambda2>=0.05.

## Baseline regime attainment after 20,000 rewires
| M | alpha | baseline regime rate | mean Gini | mean components | mean lambda2 |
|---:|---:|---:|---:|---:|---:|
| 84 | 1.8 | 0.70 | 0.1463 | 1.10 | 0.1374 |
| 84 | 2.0 | 1.00 | 0.1328 | 1.00 | 0.1723 |
| 90 | 1.8 | 0.90 | 0.1330 | 1.00 | 0.2487 |
| 90 | 2.0 | 0.90 | 0.1218 | 1.10 | 0.2105 |

Not every baseline met the predefined regime. Conditional results for baselines that did meet it are reported below.

## Recovery outcomes (all 10 trajectories per condition)
"Re-entered" means at least one sampled checkpoint met the criterion. Occupancy is the fraction of sampled post-perturbation checkpoints in-regime. Final rate is the fraction in-regime at 5,000 recovery rewires.

| M | alpha | perturbation | edges after perturbation | re-entered | final rate | occupancy | mean longest sampled residence |
|---:|---:|---|---:|---:|---:|---:|---:|
| 84 | 1.8 | topology, fixed M | 84 | 1.00 | 0.80 | 0.595 | 1,200 |
| 84 | 2.0 | topology, fixed M | 84 | 1.00 | 0.80 | 0.770 | 2,150 |
| 90 | 1.8 | topology, fixed M | 90 | 1.00 | 0.90 | 0.925 | 3,475 |
| 90 | 2.0 | topology, fixed M | 90 | 1.00 | 0.90 | 0.960 | 4,350 |
| 84 | 1.8 | permanent loss 10% | 76 | 0.90 | 0.20 | 0.115 | 250 |
| 84 | 2.0 | permanent loss 10% | 76 | 0.90 | 0.30 | 0.210 | 450 |
| 90 | 1.8 | permanent loss 10% | 81 | 1.00 | 0.40 | 0.385 | 750 |
| 90 | 2.0 | permanent loss 10% | 81 | 1.00 | 0.40 | 0.495 | 875 |
| 84 | 1.8 | permanent loss 30% | 59 | 0.00 | 0.00 | 0.000 | 0 |
| 84 | 2.0 | permanent loss 30% | 59 | 0.00 | 0.00 | 0.000 | 0 |
| 90 | 1.8 | permanent loss 30% | 63 | 0.00 | 0.00 | 0.000 | 0 |
| 90 | 2.0 | permanent loss 30% | 63 | 0.00 | 0.00 | 0.000 | 0 |

Mean first observed re-entry among trajectories that re-entered:
- Fixed-resource topology perturbation: 250–350 successful recovery rewires.
- Permanent 10% resource loss: 475–2,028 successful recovery rewires, depending on condition.
- Permanent 30% resource loss: no sampled re-entry within 5,000 rewires.

## Conditional results: only baselines initially in-regime
Baseline regime counts: M84/alpha1.8 = 7/10; M84/alpha2.0 = 10/10; M90/alpha1.8 = 9/10; M90/alpha2.0 = 9/10.

Among eligible baselines:
- Fixed-resource topology perturbation: re-entry rate 100% in every condition; final rate 71–89%.
- Permanent 10% loss: re-entry rates 86–100%; final rate 14–33%.
- Permanent 30% loss: re-entry rate 0% in every condition.

## Interpretation
1. A topology disturbance with edge count restored to its original value was followed by rapid re-entry into the operational regime in all 40 trajectories. The regime was not continuously maintained: occupancy and final rates were below 100% in several conditions.
2. Permanent 10% edge loss produced occasional re-entry, but the regime was much less persistent. Final attainment ranged from 20% to 40% across all seeds.
3. Permanent 30% edge loss produced no observed re-entry in any of the 40 trajectories during the 5,000-step recovery window.
4. Within this model, rearranging a fixed resource differs from operating with genuinely reduced resource. Rewiring can reorganize existing edges but cannot restore missing edge count.
5. These observations do not establish a universal critical resource threshold. Only two M values, two alpha values, ten seeds per condition, and a finite recovery horizon were sampled.

## Limitations
- Only 10 seeds per condition; proportions are coarse and uncertain.
- Topology perturbation removes 20% of edges and randomly refills legal edges. This includes an explicit random repair step to preserve resource; it is not a pure deletion-only event.
- Baseline warm-up was 20,000 successful rewires; not every baseline met the regime criterion. Conditional results are essential.
- Sampling every 250 operations means brief excursions may be missed.
- No confidence intervals or formal hypothesis tests were preregistered for this exploratory run.
- This is a simplified graph model; no direct claim about physical or biological systems follows.

## Data files
The local execution produced:
- omega_experiment23_timeseries.csv — all perturbation-start and recovery checkpoint observations.
- omega_experiment23_summary.csv — aggregate summary.
- omega_experiment23_baselines.csv — baseline checks.
- omega_experiment23_v1.py — reproducibility harness.

## Conclusion
The result is narrower than "the network repairs any damage": at fixed edge count, this feedback rule frequently restores the chosen statistical regime after a topology shuffle; after permanent resource loss, especially 30%, it did not do so within the tested recovery window.
