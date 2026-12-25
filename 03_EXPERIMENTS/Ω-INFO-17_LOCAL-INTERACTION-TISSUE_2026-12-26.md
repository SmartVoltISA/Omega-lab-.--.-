# Ω-INFO-17 — Local Interaction Tissue and Structural Persistence
Date: 2026-12-26

## Research question
Can repeated local interactions produce a distributed structural trace that persists after fast explicit memory has decayed, and can that trace contribute to recovery when the original interaction pattern returns?

## Design
- 12 nodes; 21 candidate undirected edges.
- Two environments, A and B, each with four correlated groups of three nodes.
- A and B share 3 edges; each has 9 context-specific edges.
- 240 observations in A, 240 in B, 360 inactive steps, then 120 observations in A.
- Independent noise levels: 0.05, 0.15, 0.30.
- 60 seeds per noise level (17100–17159); 180 streams, 1,800 method/phase records.
- All mechanisms receive the same underlying stream.
- Candidate edges are fixed by the scaffold. The experiment changes edge strengths, not the existence of edges.

## Mechanisms
1. Scaffold-only: fixed baseline edge strengths.
2. Fast explicit memory: local co-activation trace, learning rate 0.16, decay 0.075.
3. Slow tissue: local Hebbian co-activation trace, learning rate 0.003, decay 0.0001.
4. Fast tissue control: same type of local update, but decay 0.075.
5. Shuffled tissue negative control: the edge-wise co-activation values are permuted at each update, breaking the correspondence between the two interacting nodes and the candidate edge.

After the 360-step gap, fast traces decay toward baseline. Slow tissue is also allowed to decay, but at a slower rate. During the final A phase, all mechanisms continue updating from local observations.

## Primary measurements
- A-edge excess: mean edge strength above baseline across the 9 A-specific edges.
- B-edge excess: same for the 9 B-specific edges.
- A retention ratio: post-gap A-edge excess divided by its value immediately after the first A phase.
- A-vs-B selectivity: A-edge excess minus B-edge excess.
- Recovery steps: first step on return to A when A-edge excess reaches 80% of its pre-B value, capped at 120.

## Main results
At noise 0.15:
- After the gap, slow tissue retained A-edge excess 0.0380 (SD 0.0093), about 43.0% of its pre-B A trace.
- Fast explicit memory retained approximately zero A-edge excess.
- Fast-decay tissue retained approximately zero A-edge excess.
- Slow tissue also retained B-edge excess 0.0831. B was stronger because it was the most recent active environment; the tissue stored overlapping history, not a clean A-only memory.
- Shuffled tissue showed similar A and B excess (0.0683 vs 0.0696), with essentially zero A/B selectivity. Non-specific edge strengthening is therefore not equivalent to preserving the correct edge-to-interaction mapping.

Across all noise levels, slow tissue retained positive A-edge excess after the gap:
- noise 0.05: 0.0491, 44.7% of pre-B trace;
- noise 0.15: 0.0380, 43.0%;
- noise 0.30: 0.0247, 42.2%.

Paired comparisons (n=60 per noise):
- Slow tissue minus fast memory, post-gap A-edge excess:
  - noise 0.05: +0.04906, 95% CI [0.04639, 0.05172], p=1.94e-42
  - noise 0.15: +0.03799, 95% CI [0.03560, 0.04038], p=8.06e-39
  - noise 0.30: +0.02469, 95% CI [0.02252, 0.02686], p=6.34e-31
- On return to A, slow tissue showed positive A-vs-B selectivity relative to shuffled tissue:
  - noise 0.05: +0.02401, 95% CI [0.02143, 0.02660], p=2.37e-26
  - noise 0.15: +0.01996, 95% CI [0.01739, 0.02254], p=1.74e-22
  - noise 0.30: +0.01357, 95% CI [0.01106, 0.01607], p=1.13e-15
- Slow tissue recovery was much slower than fast memory:
  - noise 0.05: 85.4 vs 6.2 steps
  - noise 0.15: 89.4 vs 7.5 steps
  - noise 0.30: 88.7 vs 7.4 steps

## Interpretation
1. The experiment supports a narrow claim: slow local interaction traces can persist after a fast explicit trace has decayed.
2. The trace is distributed across edge strengths and depends on the correct mapping between local co-activation and edge identity. The shuffled control builds non-specific edge strength but does not encode A/B structure.
3. Persistence is not the same as context recall. Immediately after the gap, B traces are stronger than A traces because B occurred later. The tissue retains both histories with recency bias.
4. When A returns, slow tissue shifts toward A, but recovery is substantially slower than fast explicit memory.
5. This is not evidence of autonomous self-organization or biological tissue. The scaffold supplies the candidate edges; the model only changes their weights.

## Limitations
- Fixed candidate edge set: no edge creation, deletion, or rewiring was tested.
- A and B are synthetic correlated activity patterns.
- Slow decay and learning rates were selected by design, not learned adaptively.
- The experiment does not test capacity pressure, multi-context routing, or spontaneous tissue formation from an unconstrained graph.
- Recovery threshold is defined relative to each seed's pre-B A trace; it is a model diagnostic, not a universal measure.

## Decision
Keep the three roles separate:
- scaffold: defines possible local relations;
- fast memory: rapidly adapts and retrieves recent context;
- tissue: slowly accumulates and preserves local interaction history.

Do not merge tissue and memory into one mechanism. The next experiment should allow candidate edges to be created, weakened, removed, and rewired under a fixed connection budget, then test whether local interaction rules can form a useful tissue without a pre-specified candidate edge map.

## Reproducibility
Run: `python omega_info_17.py <output_directory>`
Dependencies: NumPy, pandas, SciPy.
Seeds: 17100–17159 for each of three noise levels.
Raw output: 1,800 rows.
