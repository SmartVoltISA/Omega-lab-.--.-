# Ω Experiment 15 — Resource-dependent organization

Date: 2026-12-26  
Status: Executed in Python; reproducibility script stored separately.

## Question
How does the stable-looking organization depend on the available number of relations, and do different initial structures converge under the same constraints?

## Model
- N=60 nodes; undirected simple graph.
- Maximum degree (local capacity)=4.
- Edge counts M={48,72,96,108}.
- Rewiring: donor u chosen proportional to (degree(u)+1)^alpha; neighbor v chosen uniformly; receiver w chosen proportional to (capacity-degree(w))^alpha among valid nodes; replace (u,v) with (w,v).
- alpha=2; 3,000 successful rewires per run.

## A. Independent resource levels
50 runs per M (200 total).

| M | Initial Gini | Final Gini | Isolated mean | Components mean | One-component runs |
|---:|---:|---:|---:|---:|---:|
| 48 | 0.3998 | 0.2685 | 4.48 | 12.94 | 0% |
| 72 | 0.2887 | 0.1705 | 0.54 | 1.78 | 46% |
| 96 | 0.1648 | 0.1098 | 0.02 | 1.02 | 98% |
| 108 | 0.0892 | 0.0729 | 0.00 | 1.00 | 100% |

## B. Resource path up and down
50 trajectories, 7 stages each (350 runs): 48 → 72 → 96 → 108 → 96 → 72 → 48.

| Stage | M | Gini before rewiring | Gini after rewiring | Components mean | One-component runs |
|---:|---:|---:|---:|---:|---:|
| 0 | 48 | 0.3982 | 0.2723 | 12.76 | 0% |
| 1 | 72 | 0.2460 | 0.1694 | 1.50 | 60% |
| 2 | 96 | 0.1418 | 0.1104 | 1.02 | 98% |
| 3 | 108 | 0.0791 | 0.0742 | 1.00 | 100% |
| 4 | 96 | 0.1284 | 0.1071 | 1.00 | 100% |
| 5 | 72 | 0.2067 | 0.1699 | 1.52 | 58% |
| 6 | 48 | 0.2980 | 0.2695 | 13.12 | 0% |

Aggregate outcomes at 72 and 96 are similar on the upward and downward paths. This is not a general proof that hysteresis is absent.

## C. Initial-condition dependence
30 runs per M and initial graph type (360 runs). Types: balanced, degree-biased centralized, and three disconnected groups.

| M | Initial type | Initial Gini | Final Gini | Components mean | Isolated mean | One-component runs |
|---:|---|---:|---:|---:|---:|---:|
| 48 | Balanced | 0.3986 | 0.2763 | 12.83 | 5.03 | 0% |
| 48 | Centralized | 0.5517 | 0.2620 | 12.53 | 4.37 | 0% |
| 48 | Fragmented | 0.3886 | 0.2773 | 12.70 | 5.23 | 0% |
| 72 | Balanced | 0.2850 | 0.1670 | 1.50 | 0.27 | 63.3% |
| 72 | Centralized | 0.3767 | 0.1696 | 1.60 | 0.40 | 60.0% |
| 72 | Fragmented | 0.2730 | 0.1671 | 1.73 | 0.57 | 50.0% |
| 96 | Balanced | 0.1635 | 0.1132 | 1.00 | 0.00 | 100% |
| 96 | Centralized | 0.1959 | 0.1058 | 1.03 | 0.03 | 96.7% |
| 96 | Fragmented | 0.1548 | 0.1108 | 1.07 | 0.07 | 93.3% |
| 108 | Balanced | 0.0877 | 0.0721 | 1.00 | 0.00 | 100% |
| 108 | Centralized | 0.0987 | 0.0730 | 1.00 | 0.00 | 100% |
| 108 | Fragmented | 0.0878 | 0.0728 | 1.00 | 0.00 | 100% |

## Execution checks
- 200 independent resource runs + 350 path runs + 360 initial-condition runs = 910.
- Every run completed 3,000 successful rewires.
- Requested edge counts were exact and degree cap 4 was respected.

## Interpretation and limits
In this model, more available edges are associated with lower degree inequality and fewer components. At M=96 and M=108, distinct initial graph classes converge to similar final Gini values and usually a connected graph. At M=48, many components remain: this rewiring rule cannot overcome the limited edge budget under the local degree cap.

This supports resource-dependent statistical organization and partial convergence in this specific stochastic graph model. It does not prove a universal natural attractor, identical full graph distributions, or multiple attractors. Similar Gini values alone are insufficient to establish identity of dynamical states.

## Next test
Hold N, M, capacity and alpha fixed; use sharply different initial degree distributions and component structures; run longer trajectories; compare full degree histograms, component-size distributions, assortativity, spectral gap (lambda_2), modularity and temporal fluctuations. Include alpha=0 and alternative rewiring rules to test whether the observed convergence is specific to the chosen feedback mechanism.
