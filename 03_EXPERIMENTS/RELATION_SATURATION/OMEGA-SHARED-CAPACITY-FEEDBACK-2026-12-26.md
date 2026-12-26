# Ω — Emergent degree inequality under shared capacity

Date: 2026-12-26

## Question
Can a center/periphery-like degree distribution arise when all entities are identical and there are no preassigned individual capacities?

## Model
- 30 entities; undirected, non-self relations.
- One shared global relation capacity K = 75.
- 3,000 steps per run; 50 seeds per condition.
- All nodes have identical rules and no individual degree cap.
- Existing edge strength decays by factor 0.998 each step; edges below 0.015 are removed.
- Repeated interaction strengthens an existing edge by 0.08, capped at 1.
- A new relation enters at strength 0.10 if capacity is available.
- At full capacity, a new relation replaces the weakest existing relation if its strength is below 0.10.

## Compared conditions
1. Uniform: both endpoints are selected uniformly at random.
2. Preferential interaction: first endpoint probability is proportional to current degree + 1; second endpoint is selected by the same rule among remaining nodes.

The second condition contains an explicit positive-feedback rule: nodes that already have more relations are more likely to be selected again. No node identity is privileged in advance.

## Results (50 runs per condition)

| Metric | Uniform | Preferential |
|---|---:|---:|
| Mean final relations | 75.00 | 75.00 |
| Mean degree | 5.00 | 5.00 |
| Degree standard deviation | 1.9212 | 5.2148 |
| Degree Gini | 0.2131 | 0.5634 |
| Mean maximum degree | 9.26 | 15.58 |
| Mean isolated entities | 0.12 | 9.42 |
| Mean replacements | 2,413.38 | 1,347.22 |
| Mean rejected candidates | 0.00 | 3.92 |

## Interpretation
Observed in this simulation:
- With identical entities and a shared global capacity, uniform interactions produce a less unequal degree distribution.
- A degree-dependent interaction probability produces a substantially more unequal distribution: some nodes accumulate many relations while many others remain isolated.
- No node was selected as a hub in advance. Which nodes become highly connected varies with random seed.

## Limits
This does not show that centralization arises spontaneously without a mechanism. The preferential-selection rule explicitly rewards already high-degree nodes. The result demonstrates that this positive feedback is sufficient in this model to produce a center/periphery-like pattern under a shared capacity constraint.

The degree Gini and isolated-node count measure structural inequality, not functional importance, information flow, resilience, or real-world centrality.

## Conclusion
Heterogeneous individual capacity is not the only route to unequal structure. With identical entities, degree-dependent interaction feedback can also produce strong inequality under a fixed global relation budget. This mechanism has a cost in the model: it increases the number of isolated entities.

Next test: weaken or reverse the degree-dependent feedback and locate the transition between relatively even networks and strongly centralized networks.
