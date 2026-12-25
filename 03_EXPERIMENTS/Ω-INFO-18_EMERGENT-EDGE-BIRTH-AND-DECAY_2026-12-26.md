# Ω-INFO-18 — Emergent Edge Birth and Decay
**Date:** 2026-12-26  
**Execution:** completed locally; 180 independent seed/noise streams; 2,160 method-phase rows.

## Research question
Can a network's edge structure emerge from local co-activation alone, without supplying the learner with a predefined candidate-edge scaffold? Does a slow trace preserve structural information across a long inactive interval, and can it selectively recover when the original context returns?

## Design
- 12 nodes; all 66 unordered node pairs are available as potential links. The learner receives no A/B edge labels or candidate edge list.
- Evaluation-only contexts: A and B each contain four groups of three nodes. They share one group; each has nine context-specific edges.
- Noise levels 0.05, 0.15, 0.30; 60 paired seeds per level (18100–18159).
- Sequence: A exposure 240 steps → B exposure 240 → no-input decay 360 → A return 120.
- Local signal for pair (i,j): x_i × x_j. A link is counted as structurally active when its learned weight is at least 0.20.
- Slow tissue: learning η=0.004, decay=0.0007. Fast tissue: η=0.08, decay=0.035. Shuffled negative control permutes pairwise co-activation values across pair identities at every update.
- All weights start at zero. No global topology or context labels are supplied to the learning rule.

## Main findings
At noise 0.15:
- After the no-input gap, slow tissue retained an average of 3.57 active edges, while fast tissue retained 0.
- Slow tissue's mean A-edge weight was 0.1317; fast tissue's was approximately zero. However B-edge weight was higher (0.1849), reflecting recency of context B.
- On A return, slow tissue produced mean A-minus-B edge weight +0.0351. Fast tissue produced +0.1249. Slow tissue therefore retained history but was less rapidly selective for the returning A context.
- Shuffled control produced near-zero A/B selectivity, showing that correct assignment of co-activation to pair identities matters.

Across noise levels:
- Slow tissue retained significantly more A-edge weight than fast tissue after the gap: paired mean differences 0.1360 (noise .05), 0.1317 (.15), and 0.1219 (.30); all p < 4e-68.
- Slow tissue was more A-selective than shuffled control on return: paired mean selectivity differences +0.0415, +0.0357, +0.0249; all p < 6e-33.
- At high noise (.30), the number of active slow-tissue links after the gap fell to 0.20 on average; the structural signal degrades substantially with noise.

## Interpretation
The simulation demonstrates a narrow but useful result: pair-specific local co-activation can create a sparse weighted graph from an initially empty set of links, and slow decay can preserve part of that graph through a long no-input interval. The graph is not given as an edge scaffold; all 66 pairs are eligible and weights cross a threshold only through local updates.

But persistence is not the same as recall. The more recent B structure often remains stronger than A after the gap. When A returns, slow tissue becomes more A-selective than the shuffled control, but it does not match the fast tissue's rapid context adaptation. The system currently behaves like a slowly changing structural trace with recency bias, not a context-addressable memory.

## Important caveats
1. The 12 nodes and all 66 possible pairs are fixed; the model creates and suppresses weighted links, not new nodes.
2. The A/B grouping is known to the evaluator only; it is used to score results, not to drive learning.
3. The shuffled negative control has a different effective edge-specific signal by design; it tests whether pair identity matters, not a fully matched alternative learning algorithm.
4. The model uses a simple binary co-activation rule and hand-chosen learning/decay constants. No parameter sweep or out-of-distribution generalization test was performed.
5. These are results of this simulation, not evidence of biological memory, physical law, consciousness, or AGI.

## Conclusion
**Supported:** a sparse weighted interaction graph can emerge from local pairwise activity without a predefined A/B edge map; slow local traces can persist through an inactive interval; pair identity contributes to context-specific structure.

**Not yet supported:** robust retrieval of older contexts, adaptive selection between fast and slow plasticity, autonomous node creation, or general-purpose memory.

## Reproducibility
`omega_info_18.py` regenerates raw seed-level results, summary, paired comparisons, and edge-level diagnostics. The raw output contains 2,160 rows; 60 seeds per noise level and method.