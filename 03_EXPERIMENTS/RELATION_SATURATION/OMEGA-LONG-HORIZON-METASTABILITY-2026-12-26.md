# Ω Experiment 17 — Long-horizon stability and metastability

Date: 2026-12-26  
Status: Executed in Python; report and reproduction code archived.  
Scope: stochastic graph model only; no claim of a universal natural law.

## Question
At fixed N, edge count, local capacity and rewiring rule, do very different initial structures converge to a common statistical regime? Do long-lived intermediate states or persistent differences remain?

## Protocol
- N=60, M=96 undirected simple edges, maximum degree 4.
- Initial structures: balanced random, degree-biased centralized, and three disconnected groups.
- Feedback modes: alpha=0 control and alpha=2 negative-feedback rewiring.
- 3 independent seeds per initial type and feedback mode: 18 trajectories.
- Each trajectory: 100,000 successful rewires.
- Measurements at 0, 20,000, 50,000 and 100,000 successful rewires.
- Metrics: Gini degree inequality, isolated nodes, component count, algebraic connectivity lambda_2, modularity, degree assortativity.

## Results

### alpha=2

| Initial type | Step | Gini | Isolated mean | Components mean | lambda_2 mean |
|---|---:|---:|---:|---:|---:|
| Balanced | 0 | 0.1605 | 0.00 | 1.00 | 0.2422 |
| Balanced | 20,000 | 0.1197 | 0.00 | 1.00 | 0.2743 |
| Balanced | 50,000 | 0.1122 | 0.33 | 1.33 | 0.2355 |
| Balanced | 100,000 | 0.1120 | 0.00 | 1.00 | 0.3172 |
| Centralized | 0 | 0.1922 | 5.33 | 7.00 | 0.0000 |
| Centralized | 20,000 | 0.1156 | 0.00 | 1.00 | 0.3182 |
| Centralized | 50,000 | 0.1072 | 0.00 | 1.00 | 0.3126 |
| Centralized | 100,000 | 0.1056 | 0.00 | 1.00 | 0.3326 |
| Fragmented | 0 | 0.1554 | 0.33 | 3.33 | 0.0000 |
| Fragmented | 20,000 | 0.1147 | 0.00 | 1.00 | 0.2808 |
| Fragmented | 50,000 | 0.1120 | 0.00 | 1.00 | 0.3440 |
| Fragmented | 100,000 | 0.1101 | 0.00 | 1.00 | 0.2354 |

### alpha=0 control

| Initial type | Step | Gini | Isolated mean | Components mean | lambda_2 mean |
|---|---:|---:|---:|---:|---:|
| Balanced | 0 | 0.1605 | 0.00 | 1.00 | 0.2422 |
| Balanced | 20,000 | 0.1681 | 1.67 | 2.67 | 0.0000 |
| Balanced | 50,000 | 0.1550 | 1.67 | 2.67 | 0.0000 |
| Balanced | 100,000 | 0.1683 | 1.33 | 2.33 | 0.0000 |
| Centralized | 0 | 0.1922 | 5.33 | 7.00 | 0.0000 |
| Centralized | 20,000 | 0.1613 | 1.00 | 2.00 | 0.0641 |
| Centralized | 50,000 | 0.1660 | 1.67 | 2.67 | 0.0000 |
| Centralized | 100,000 | 0.1602 | 1.67 | 2.67 | 0.1099 |
| Fragmented | 0 | 0.1554 | 0.33 | 3.33 | 0.0000 |
| Fragmented | 20,000 | 0.1501 | 1.33 | 2.33 | 0.0000 |
| Fragmented | 50,000 | 0.1705 | 1.67 | 2.67 | 0.0000 |
| Fragmented | 100,000 | 0.1619 | 1.67 | 3.00 | 0.0000 |

## Interpretation

1. With alpha=2, all three initial classes reached a single connected component in all three sampled trajectories by 20,000 steps. At 50,000, one balanced trajectory was temporarily disconnected; by 100,000 all three balanced runs were connected again. This is evidence of a stable statistical regime with fluctuations, not proof of a strict invariant attractor.
2. At 100,000 steps, final Gini values for alpha=2 were close: 0.1056–0.1120 across the three initial classes. This is consistent with convergence toward a common statistical organization.
3. The alpha=0 control remained more unequal (Gini about 0.160–0.168) and typically fragmented, showing that the selected feedback rule matters in this model.
4. lambda_2 stayed positive in connected alpha=2 samples, but its variation across checkpoints indicates that connectivity strength fluctuates; the state is not static.
5. The sample is small (3 seeds per condition). These findings are exploratory and need larger replication and additional controls.

## Important distinction
A statistical attractor means convergence of distributions or macroscopic observables, not restoration of the same edge set. The present experiment measured macroscopic observables, not edge-set identity or formal basin boundaries. It therefore does not establish multiple attractors or rule out metastability on longer timescales.

## Next test
Increase independent seeds, compare full degree and component-size distributions, compute temporal autocorrelation and residence times, and test whether trajectories started from different initial conditions remain statistically indistinguishable under longer observation. Add perturbation-and-release trials at fixed M to estimate recovery times and basin boundaries.
