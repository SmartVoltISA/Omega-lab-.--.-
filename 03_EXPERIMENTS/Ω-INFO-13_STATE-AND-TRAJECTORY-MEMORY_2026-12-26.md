# Ω-INFO-13 — Separate State and Trajectory Memory
Date: 2026-12-26
Status: completed simulation; results are specific to this synthetic online prediction task.

## Question
Does a separate trajectory channel improve context-sensitive retrieval beyond state memory alone? Does destroying transition order remove that benefit?

## Preregistered comparisons
- No memory: running global response mean.
- State-only: retrieve by current cue.
- Trajectory-only: retrieve by previous cue and previous observed response.
- Combined: retrieve by current cue plus previous cue and previous response.
- Shuffled-transition negative control: previous-state features are independently permuted, breaking their temporal alignment.
- Oracle: separate response bank keyed by true context; upper-bound control, not a deployable method.

## Task and protocol
- Four regimes: A, B, C1, C2.
- C1 and C2 have identical cue centers but different response centers.
- Stream: A → B → A → C1 → C2 → C1 → A.
- 24 observations per block; 168 observations per stream.
- 60 seeds per noise level; noise SD = 0.25, 0.60, 1.00; 180 streams total.
- Online prediction is evaluated before updating memory at each observation.
- MSE is mean squared response prediction error; hit rate is fraction of predictions with MSE < 0.20.
- Prototype novelty threshold 1.65; output update rate 0.18.
- All ordinary methods receive the same stream and observation budget. The oracle is explicitly privileged with true labels.
- This is engineered online memory. No claim of emergent, biological, or AGI memory is made.

## Results
Mean MSE and mean number of prototypes:

| Noise | Method | MSE | Mean prototypes |
|---:|---|---:|---:|
| 0.25 | No memory | 2.0080 | — |
| 0.25 | State-only | 0.4693 | 3.00 |
| 0.25 | Trajectory-only | 0.3586 | 5.00 |
| 0.25 | Combined | 0.2969 | 9.00 |
| 0.25 | Shuffled transition | 1.5345 | 33.93 |
| 0.25 | Oracle | 0.1213 | — |
| 0.60 | No memory | 2.3232 | — |
| 0.60 | State-only | 1.0523 | 5.67 |
| 0.60 | Trajectory-only | 0.9292 | 18.10 |
| 0.60 | Combined | 1.0605 | 40.47 |
| 0.60 | Shuffled transition | 2.3350 | 85.10 |
| 0.60 | Oracle | 0.4628 | — |
| 1.00 | No memory | 2.9984 | — |
| 1.00 | State-only | 2.4714 | 12.13 |
| 1.00 | Trajectory-only | 2.5182 | 52.03 |
| 1.00 | Combined | 2.7269 | 111.85 |
| 1.00 | Shuffled transition | 3.1704 | 139.15 |
| 1.00 | Oracle | 1.2359 | — |

## Paired comparisons against no memory
Mean improvement is no-memory MSE minus method MSE; positive means lower error than no memory.
- Noise 0.25: state +1.5387; trajectory +1.6494; combined +1.7111; shuffled +0.4734.
- Noise 0.60: state +1.2709; trajectory +1.3940; combined +1.2627; shuffled −0.0118 (not significant, p=0.564).
- Noise 1.00: state +0.5270; trajectory +0.4802; combined +0.2715; shuffled −0.1720 (p=4.13e−11).

All 60-seed paired comparisons for the main conditions and confidence intervals are in the paired-comparisons CSV.

## Interpretation
1. At low noise, transition history adds predictive information. Trajectory-only outperforms state-only; combined performs best among ordinary methods.
2. The shuffled-transition control loses most of the benefit. At medium noise it is statistically indistinguishable from no memory; at high noise it is worse.
3. At medium/high noise, the current nearest-prototype method fragments: prototype counts rise sharply, especially for combined features. Adding more features without uncertainty handling and capacity control can make memory less stable.
4. The combined channel is not uniformly best. At medium and high noise, state-only or trajectory-only is better. A real architecture should gate channels by reliability rather than concatenate them with equal status.
5. Oracle remains better, as expected, but is not a fair deployable baseline because it receives the true context.

## Limitations
- The stream is synthetic and has four predefined regimes; labels are hidden from ordinary methods but known to the experiment designer.
- Current implementation uses online nearest-prototype retrieval, not a true graph of transitions.
- No explicit merge/split operation is implemented in this experiment.
- Prototype counts are a fragmentation diagnostic, not proof of a correct number of latent contexts.
- The shuffled control destroys transition alignment but also changes the distribution of feature pairings; interpret as a negative control, not a perfect causal isolation.
- No memory-capacity cap was imposed; fragmentation under noise is therefore a known algorithmic weakness.

## Next experiment: Ω-INFO-14
Implement a bounded transition graph with:
- separate confidence for state and transition channels;
- adaptive gating between state-only, trajectory-only, and combined retrieval;
- merge proposals requiring both response compatibility and transition compatibility;
- split proposals requiring persistent multimodality and predictive disagreement;
- hysteresis / minimum evidence before merge or split;
- explicit capacity budget and a least-useful trace policy;
- shuffled transitions, random transitions, and no-transition negative controls.
Measure predictive error, recovery latency, false merge/split rates, prototype count, capacity use, and calibration of abstention.

## Reproducibility
Run `python omega_info_13.py` with NumPy, pandas, SciPy. Fixed seeds and parameters are in the script. It writes seed-level data, summary, and paired comparisons CSV files.
