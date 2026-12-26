# Ω Experiment 21 — Duration and criterion sensitivity
Date: 2026-12-26

## Question
Does the transition pattern around M={78,84,90} persist when trajectories are extended and the operational definition of the target regime is varied?

## Executed protocol
- N=60, maximum degree CAP=4, undirected simple graph.
- M={78,84,90}; feedback alpha={1.5,1.8,2.0}.
- 5 independent seeds per condition: 45 trajectories.
- 30,000 successful rewiring operations per trajectory.
- Total: 1,350,000 successful rewiring operations.
- Metrics sampled at 15,000 and 30,000 operations: degree Gini, connected components, isolated nodes, algebraic connectivity lambda2, edge count, maximum degree.
- All 45 trajectories completed; all retained exact M and respected maximum degree 4.
- This was a reduced exploratory run, not a high-powered estimate. An initial larger attempt exceeded the execution time limit and was discarded; only the completed 45-trajectory run is reported.

## Base criterion
One component, zero isolates, Gini<=0.15, lambda2>=0.05.

| M | alpha | rate at 15k | rate at 30k |
|---:|---:|---:|---:|
| 78 | 1.5 | 0.00 | 0.00 |
| 78 | 1.8 | 0.00 | 0.40 |
| 78 | 2.0 | 0.60 | 0.40 |
| 84 | 1.5 | 0.40 | 0.40 |
| 84 | 1.8 | 0.80 | 0.80 |
| 84 | 2.0 | 0.40 | 1.00 |
| 90 | 1.5 | 0.80 | 0.80 |
| 90 | 1.8 | 1.00 | 1.00 |
| 90 | 2.0 | 1.00 | 0.80 |

## Mean structural metrics
Means across the 5 seeds in each cell.

| M | alpha | step | Gini | Components | Isolates | lambda2 |
|---:|---:|---:|---:|---:|---:|---:|
| 78 | 1.5 | 15k | 0.1794 | 1.8 | 0.6 | 0.0454 |
| 78 | 1.5 | 30k | 0.1713 | 1.4 | 0.4 | 0.0797 |
| 78 | 1.8 | 15k | 0.1624 | 1.2 | 0.0 | 0.0862 |
| 78 | 1.8 | 30k | 0.1550 | 1.0 | 0.0 | 0.1066 |
| 78 | 2.0 | 15k | 0.1392 | 1.2 | 0.2 | 0.0977 |
| 78 | 2.0 | 30k | 0.1568 | 1.2 | 0.2 | 0.0812 |
| 84 | 1.5 | 15k | 0.1540 | 1.4 | 0.2 | 0.0783 |
| 84 | 1.5 | 30k | 0.1556 | 1.4 | 0.4 | 0.0995 |
| 84 | 1.8 | 15k | 0.1437 | 1.0 | 0.0 | 0.1553 |
| 84 | 1.8 | 30k | 0.1407 | 1.0 | 0.0 | 0.1422 |
| 84 | 2.0 | 15k | 0.1477 | 1.2 | 0.2 | 0.1304 |
| 84 | 2.0 | 30k | 0.1335 | 1.0 | 0.0 | 0.1478 |
| 90 | 1.5 | 15k | 0.1294 | 1.4 | 0.4 | 0.1824 |
| 90 | 1.5 | 30k | 0.1379 | 1.0 | 0.0 | 0.2064 |
| 90 | 1.8 | 15k | 0.1171 | 1.0 | 0.0 | 0.2533 |
| 90 | 1.8 | 30k | 0.1330 | 1.0 | 0.0 | 0.2090 |
| 90 | 2.0 | 15k | 0.1308 | 1.0 | 0.0 | 0.2173 |
| 90 | 2.0 | 30k | 0.1200 | 1.2 | 0.2 | 0.1769 |

## Criterion sensitivity
Tested Gini limits {0.13,0.15,0.17} crossed with lambda2 limits {0.03,0.05,0.08}; connectedness and zero isolates remained mandatory.

Mean regime attainment across all 9 (M,alpha) cells and 5 seeds:

| Gini limit | lambda2 limit | 15k mean rate | 30k mean rate |
|---:|---:|---:|---:|
| 0.13 | 0.03 | 0.267 | 0.244 |
| 0.13 | 0.05 | 0.267 | 0.244 |
| 0.13 | 0.08 | 0.267 | 0.244 |
| 0.15 | 0.03 | 0.556 | 0.622 |
| 0.15 | 0.05 | 0.556 | 0.622 |
| 0.15 | 0.08 | 0.556 | 0.600 |
| 0.17 | 0.03 | 0.756 | 0.844 |
| 0.17 | 0.05 | 0.756 | 0.844 |
| 0.17 | 0.08 | 0.756 | 0.778 |

## Interpretation
1. The qualitative resource ordering remains visible: M=90 generally meets the base criterion more often than M=78; M=84 is intermediate.
2. Extending from 15k to 30k did not produce a uniform improvement in every cell. Some rates rose, some fell, and the seed count is too small to infer monotonic convergence.
3. The classification is sensitive to the Gini cutoff: across all cells, the mean endpoint rate at 30k changes from 0.244 at Gini<=0.13 to 0.622 at Gini<=0.15 and 0.844 at Gini<=0.17.
4. Changing lambda2 from 0.03 to 0.08 had comparatively little effect in this sample; degree inequality and connectedness/isolates drove most classification changes.
5. Therefore the broad resource-feedback pattern is supported within this model, but the exact location and sharpness of a “transition boundary” are criterion-dependent and not established as a universal threshold.

## Limitations
- Only 5 seeds per condition; rates move in increments of 0.2 and are noisy.
- 30k operations is longer than the 20k map but does not establish asymptotic behavior.
- Two checkpoints cannot estimate autocorrelation, residence time, or true stationarity.
- Thresholds are operational choices, not physical constants.
- This is a graph-model result, not empirical confirmation about natural systems.

## Next step
If continuing, increase seeds to at least 30 in the M=78/84/90 boundary cells and record denser time series (for example every 1,000 rewires) while keeping the regime criterion preregistered.
