# Ω — Heterogeneous node capacity and emergent center/periphery

Date: 2026-12-26

## Question
Can a center/periphery-like degree structure emerge without predesignating a central node, when entities have different limits on the number of relations they can maintain?

## Model
- 30 entities; undirected, non-self relations.
- 3,000 interaction steps per run.
- 50 independent seeds per condition (seeds 0–49).
- Each step: all existing edge strengths decay by factor 0.998; edges below 0.015 are removed; then one uniformly random unordered pair is selected.
- If the pair already has an edge, its strength increases by 0.08, capped at 1.
- If no edge exists, it is created at strength 0.10 only if both endpoints are below their individual degree limits.
- Otherwise the candidate relation is rejected.
- No rewiring or explicit hub-selection rule.

### Conditions
1. Homogeneous: all 30 entities have degree capacity 5.
2. Heterogeneous: capacities are the fixed multiset [2,3,4,4,4,4,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,5,6,6,6,6,6,7,8,9], shuffled across entity identities per seed. Mean capacity = 5.

## Results (50 runs per condition)

| Metric | Homogeneous | Heterogeneous |
|---|---:|---:|
| Mean final relations | 73.30 | 75.22 |
| Mean degree | 4.8867 | 5.0147 |
| Degree standard deviation | 0.3202 | 1.2857 |
| Degree Gini | 0.0204 | 0.1285 |
| Mean maximum degree | 5.00 | 8.70 |
| Mean isolated entities | 0.00 | 0.00 |
| Mean relation strength | 0.1001 | 0.0987 |
| Capacity–degree Pearson correlation | 0.0000 | 0.9544 |
| Capacity–degree rank correlation | 0.0000 | 0.9172 |

## Interpretation
Observed in this model:
- Equal node capacities produce a comparatively even degree distribution.
- Heterogeneous node capacities produce a wider degree distribution.
- Nodes with larger permitted capacities tend to end with more relations.
- No node was designated as a hub; the degree heterogeneity followed the assigned capacity heterogeneity.

## Limits
This does NOT show that natural systems necessarily form centers and peripheries. The model directly assigns different capacity limits to entities, so it tests the consequence of heterogeneous capacity, not the origin of that heterogeneity. The interaction process is uniformly random and the capacity distribution is imposed, not learned.

The model also does not establish that high-degree nodes are functionally central, influential, or more important; degree is the only structural measure used here.

## Conclusion
The tested mechanism is supported within the simulation: heterogeneous individual relation limits are sufficient to produce a more unequal degree distribution and a center/periphery-like pattern without explicitly selecting a hub.

Next useful test: keep individual capacities equal but introduce a shared finite resource consumed by relations, to see whether unequal degree distribution can arise without preassigned node capacities.
