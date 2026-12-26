# Ω — Combined global and local relation capacity

Date: 2026-12-26

## Question
What structure appears when identical entities have both a global relation limit and an identical local degree limit?

## Model
- N=60 identical entities; undirected unique non-self relations.
- All possible pairs are placed in a uniformly random order; each is considered at most once.
- Accept a pair only if total edges < K and both endpoint degrees < c.
- No preferential attachment, heterogeneous attributes, weights, decay, or rewiring.
- 30 independent seeds per condition.
- Local theoretical edge ceiling: N*c/2.
- K is 25%, 50%, 75%, 100%, or 125% of that ceiling.

This is a static greedy random-order construction, not a dynamical model.

## Results
Averages across 30 seeds:

| c | K | Edges | Degree SD | Degree Gini | Isolated | At local cap |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 15 | 15.000 | 0.6645 | 0.6530 | 35.800 | 5.800 |
| 2 | 30 | 30.000 | 0.8024 | 0.4351 | 19.367 | 19.367 |
| 2 | 45 | 45.000 | 0.7044 | 0.2278 | 7.433 | 37.433 |
| 2 | 60 | 59.833 | 0.0401 | 0.0028 | 0.133 | 59.800 |
| 2 | 75 | 59.833 | 0.0401 | 0.0028 | 0.133 | 59.800 |
| 4 | 30 | 30.000 | 0.9933 | 0.5230 | 22.333 | 1.133 |
| 4 | 60 | 60.000 | 1.2518 | 0.3499 | 7.500 | 9.267 |
| 4 | 90 | 90.000 | 1.1395 | 0.1999 | 1.400 | 28.200 |
| 4 | 120 | 119.733 | 0.0606 | 0.0022 | 0.000 | 59.633 |
| 4 | 150 | 119.733 | 0.0606 | 0.0022 | 0.000 | 59.633 |
| 6 | 45 | 45.000 | 1.1962 | 0.4320 | 13.500 | 0.133 |
| 6 | 90 | 90.000 | 1.5812 | 0.2957 | 2.633 | 4.767 |
| 6 | 135 | 135.000 | 1.4874 | 0.1796 | 0.367 | 21.533 |
| 6 | 180 | 179.467 | 0.1136 | 0.0029 | 0.000 | 59.300 |
| 6 | 225 | 179.467 | 0.1136 | 0.0029 | 0.000 | 59.300 |
| 8 | 60 | 60.000 | 1.3792 | 0.3781 | 8.200 | 0.033 |
| 8 | 120 | 120.000 | 1.8516 | 0.2596 | 0.767 | 2.767 |
| 8 | 180 | 180.000 | 1.7783 | 0.1640 | 0.067 | 17.467 |
| 8 | 240 | 238.933 | 0.2335 | 0.0044 | 0.000 | 58.800 |
| 8 | 300 | 238.933 | 0.2335 | 0.0044 | 0.000 | 58.800 |

## Observations
1. With a global cap substantially below the local ceiling, the greedy random process can leave many entities isolated and produce an uneven degree distribution.
2. As the global cap approaches the local ceiling, degree inequality falls sharply in these runs.
3. Increasing K above the local ceiling does not increase the number of accepted relations: the local limit becomes binding.
4. Near saturation, the edge count is close to N*c/2. Some runs stop slightly below the theoretical ceiling because a greedy random ordering can produce a maximal, but not maximum-cardinality, feasible graph.

## Interpretation — limited
The model exhibits two regimes:
- global-cap-limited: random allocation leaves uneven degree counts;
- local-cap-limited: nearly all entities approach the same local degree limit.

This does not establish a universal law or a physical phase transition. It demonstrates a parameter-dependent change in this specific algorithm.

## Limitations
Static construction; no repeated interaction, reinforcement, decay, relation quality, direction, multiplicity, or external costs. Candidate pairs are sampled without replacement. Results are averages over 30 seeds, not a proof for every ordering.

## Reproduction
Run `python omega_combined_capacity_v1.py` with NumPy and pandas installed.
