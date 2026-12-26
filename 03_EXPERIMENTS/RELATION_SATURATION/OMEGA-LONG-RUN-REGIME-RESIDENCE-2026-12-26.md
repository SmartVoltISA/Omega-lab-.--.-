# Ω Experiment 22 — Long-run regime residence
Date: 2026-12-26

## Research question
Do trajectories merely enter the predefined structural regime, or do they remain there for sustained periods? Measure regime occupancy and residence using dense checkpoints.

## Protocol
- N=60; undirected simple graph; maximum degree CAP=4.
- Resource M={78,84,90}; feedback alpha={1.5,1.8,2.0}.
- 30 independent seeds per (M, alpha): 270 trajectories.
- 30,000 successful rewiring operations per trajectory.
- Total successful operations: 8,100,000.
- Record state every 1,000 successful operations: 30 checkpoints per trajectory, 8,100 records total.
- Every trajectory completed 30,000 successful operations; edge count remained M and maximum degree did not exceed 4.
- Seed schedule: 202612280000 + int(alpha*10)*100000 + M*100 + seed_index; step RNG seed+900001.

## Fixed regime definition
A checkpoint is in-regime iff:
1. exactly one connected component;
2. zero isolated nodes;
3. degree Gini <= 0.15;
4. algebraic connectivity lambda2 >= 0.05.

The criterion was fixed throughout this experiment.

## Results by condition
- Occupancy: fraction of 30 sampled checkpoints in-regime, averaged across 30 trajectories.
- Final rate: fraction of trajectories in-regime at 30,000.
- Entered rate: fraction that entered at least once.
- First entry: mean first observed checkpoint among trajectories that entered.
- Longest residence: mean longest consecutive run of in-regime checkpoints per trajectory.
- Entries: mean number of separate observed in-regime episodes per trajectory.

| M | alpha | Occupancy | Final rate | Entered rate | First entry (k steps) | Longest residence (k steps) | Episodes |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 78 | 1.5 | 0.056 | 0.033 | 0.767 | 7.174 | 0.800 | 1.633 |
| 78 | 1.8 | 0.196 | 0.233 | 1.000 | 5.533 | 1.767 | 4.733 |
| 78 | 2.0 | 0.356 | 0.300 | 1.000 | 2.767 | 2.933 | 7.033 |
| 84 | 1.5 | 0.330 | 0.267 | 1.000 | 2.767 | 2.567 | 6.800 |
| 84 | 1.8 | 0.611 | 0.500 | 1.000 | 1.667 | 5.400 | 7.800 |
| 84 | 2.0 | 0.754 | 0.867 | 1.000 | 1.467 | 8.600 | 6.200 |
| 90 | 1.5 | 0.716 | 0.733 | 1.000 | 1.500 | 7.700 | 6.567 |
| 90 | 1.8 | 0.903 | 1.000 | 1.000 | 1.067 | 16.133 | 3.633 |
| 90 | 2.0 | 0.959 | 0.933 | 1.000 | 1.033 | 22.100 | 2.067 |

## Interpretation
1. Resource and feedback strength jointly affect residence. At M=90 and alpha=1.8 or 2.0, trajectories spent about 90–96% of sampled time in the defined regime.
2. At M=78, even alpha=2.0 produced only 35.6% mean occupancy; entering the regime did not mean remaining there.
3. At M=84, alpha=2.0 produced 75.4% occupancy and 86.7% final attainment, while alpha=1.5 produced only 33.0% occupancy.
4. The mean longest observed residence increased with resource/feedback in the broad pattern, from 0.8k steps at (78,1.5) to 22.1k at (90,2.0).
5. The number of episodes is not itself a stability score: repeated entries can indicate frequent exits and returns. At (90,2.0), fewer episodes and longer residence are consistent with longer uninterrupted stays.
6. This is evidence of sustained statistical regime occupancy within this particular rewiring model, not proof of an invariant attractor in nature.

## Important measurement limitations
- Checkpoints are spaced 1,000 successful operations apart. Entry and exit times are interval-censored; brief episodes between checkpoints are missed.
- “Longest residence” is the longest consecutive sequence of observed in-regime checkpoints multiplied by 1,000. It is a sampled lower-resolution estimate, not an exact continuous residence duration.
- The 30,000-step horizon does not establish asymptotic stationarity.
- The regime depends on operational thresholds Gini<=0.15 and lambda2>=0.05.
- 30 seeds per condition improve on the prior five-seed study but do not eliminate sampling uncertainty.
- A reproduction harness is archived alongside this report; rerun it independently before treating the code as a separate replication.

## Next test
For the strongest candidate (M=90, alpha=1.8/2.0) and the intermediate candidate (M=84, alpha=2.0), test perturbation-and-return while preserving edge count, and separately test permanent resource loss. These must remain distinct protocols.
