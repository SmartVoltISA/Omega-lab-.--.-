# Ω Experiment 16 — Long-run structure and initial-condition convergence

Date: 2026-12-26  
Status: Executed in Python; 120 trajectories, 480 measurement checkpoints.  
Model: N=60, M=96, undirected simple graph, maximum degree 4.

## Question
At fixed resource level and identical local constraints, do very different initial graph structures converge under the same rewiring dynamics? Does negative feedback (alpha=2) behave differently from a neutral control (alpha=0), and do the full structural metrics support the Gini-only picture?

## Protocol
- Initial graph classes: balanced random, degree-biased centralized, and fragmented into three disconnected groups.
- Two dynamics: alpha=0 control and alpha=2 feedback.
- 20 independent seeds per initial class and dynamics.
- Each trajectory: 20,000 successful rewires.
- Metrics recorded at 0, 3,000, 10,000, and 20,000 successful rewires.
- Total: 3 × 2 × 20 = 120 trajectories; 480 checkpoints; 2.4 million successful rewires.
- Rewiring preserves M=96 and the local degree cap of 4.

## Final results at 20,000 successful rewires

| Initial class | alpha | Gini | Isolated mean | Components mean | Largest component mean | Assortativity | lambda_2 | Modularity |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Balanced | 0 | 0.1627 | 1.65 | 2.65 | 58.35 | -0.0428 | 0.0225 | 0.4932 |
| Balanced | 2 | 0.1071 | 0.00 | 1.00 | 60.00 | -0.0022 | 0.2962 | 0.5234 |
| Centralized | 0 | 0.1596 | 1.70 | 2.75 | 58.20 | -0.0143 | 0.0536 | 0.4988 |
| Centralized | 2 | 0.1080 | 0.00 | 1.00 | 60.00 | 0.0078 | 0.2796 | 0.5188 |
| Fragmented | 0 | 0.1618 | 1.75 | 2.80 | 58.15 | -0.0279 | 0.0251 | 0.4958 |
| Fragmented | 2 | 0.1073 | 0.00 | 1.00 | 60.00 | -0.0204 | 0.3073 | 0.5113 |

## Final degree histograms

Mean number of nodes with degree k, for k = 0,1,2,3,4:

| Initial class | alpha=0 | alpha=2 |
|---|---|---|
| Balanced | [1.65, 3.65, 7.30, 15.85, 31.55] | [0.00, 0.60, 7.10, 32.00, 20.30] |
| Centralized | [1.70, 3.65, 6.25, 17.75, 30.65] | [0.00, 0.35, 7.75, 31.45, 20.45] |
| Fragmented | [1.75, 3.55, 6.90, 16.55, 31.25] | [0.00, 0.50, 7.30, 31.90, 20.30] |

## Interpretation

1. With alpha=2, the three initial classes converge to very similar final degree histograms and Gini values. All 60-node graphs are connected in all 60 final alpha=2 runs.
2. The alpha=2 runs have a much larger algebraic connectivity lambda_2 than alpha=0 in this protocol, consistent with stronger global connectivity.
3. With alpha=0, final Gini values are also similar across initial classes, but graphs remain fragmented on average (2.65–2.80 components) and retain isolated nodes.
4. The modularity values are around 0.51–0.52 for alpha=2 and around 0.49–0.50 for alpha=0. Modularity alone does not establish distinct attractors; it depends on the graph and community-detection procedure.
5. At 20,000 steps, alpha=2 outcomes appear statistically similar across these three starting classes. This supports convergence toward a common statistical regime for this specific fixed parameter set, not proof that the full Markov chain has a unique mathematical attractor.

## Important limits

- Only 20 seeds per condition were tested.
- The process is stochastic and finite; longer runs and uncertainty intervals are still needed.
- Degree histograms, Gini, component counts, assortativity, lambda_2 and modularity are summaries, not the full graph-state distribution.
- The rewiring rule itself encodes negative feedback through donor and receiver selection. The experiment demonstrates consequences of that specified rule, not spontaneous emergence of the rule.
- A proper multiple-attractor test needs evidence of persistent, reproducible differences at identical parameters after long runs, including basin tests and transition/escape experiments.

## Next experiment

Test for metastability and basin dependence at N=60, M=96, cap=4, alpha=2. Start from deliberately extreme states with the same edge count: near-regular connected, highly centralized, and fragmented. Track metrics over longer windows and test whether apparently distinct states persist or eventually converge. Include repeated runs and transition/escape tests.
