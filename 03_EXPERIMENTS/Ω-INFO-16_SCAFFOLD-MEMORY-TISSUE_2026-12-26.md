# Ω-INFO-16 — Scaffold, Mobile Memory, and Tissue Formation
Date: 2026-12-26

## Executive result

A three-layer synthetic architecture was implemented and tested:
1. **Scaffold** — a fixed connected backbone of 12 nodes and 16 undirected edges.
2. **Mobile memory** — a directed transition trace with exponential decay and online reinforcement.
3. **Tissue** — a slower structural realization that follows the normalized memory trace.

The experiment completed 630 runs: 30 independent seeds at each of three transition-noise levels, across seven methods. The standalone Python script was executed successfully (exit code 0); its raw and summary outputs matched the in-memory results numerically.

This is evidence about a deliberately simplified computational model only. It is not evidence of biological tissue, general self-organization, or AGI.

## Research question

Can a stable structural scaffold, a movable record of past transitions, and a slower tissue-like network be kept as separate layers while the system adapts to a changed environment and later recovers an earlier organization?

## Preregistered hypotheses

- H1: The fixed scaffold remains connected while learned transition organization changes.
- H2: Mobile memory improves adaptation to a changed transition regime compared with the scaffold alone.
- H3: A tissue layer driven by memory can recover the current transition structure, but may lag behind the underlying memory.
- H4: Shuffling transition-memory associations degrades performance.
- H5: Tissue should outperform direct memory. This is an explicit challenge hypothesis, not an assumption.

## Model and protocol

### Scaffold
- 12 nodes.
- Four local triads, each fully connected internally.
- Four weak bridges connect the triads into one connected undirected graph.
- 16 undirected edges; no self-loops.
- Scaffold is immutable in this experiment. Its integrity score of 1.0 is therefore a construction invariant, not an emergent result.

### Environment
Three consecutive phases:
- A: each node transitions to the next node within its triad.
- B: each node transitions to the same position in the next triad.
- A_return: the original A mapping returns.

Each phase has 240 rounds. Every round samples a transition from all 12 source nodes. Noise levels 0.05, 0.15, and 0.30 replace the intended destination with a uniformly random node.

There are 30 seeds per noise level (16200–16229), giving 90 independent environment streams. The same pre-generated observations are supplied to every method for a given seed/noise pair, enabling paired comparisons.

### Memory
- Directed transition matrix M.
- At each round M decays by factor 0.997.
- Observed transitions are reinforced after prediction.
- No future observations or hidden phase labels are available to the learner.

### Tissue
- Matrix T begins uniform.
- After memory update, T moves 15% toward the row-normalized memory matrix per round.
- Prediction uses the tissue matrix plus a weak scaffold bias.
- Thus tissue is a low-pass structural realization of memory, not an independently self-organizing substrate.

### Methods
1. scaffold_only
2. memory_only
3. scaffold_memory
4. scaffold_tissue
5. shuffled_memory (negative control)
6. random_tissue (negative control)
7. uniform (uninformed baseline)

### Metrics
- Top-1 next-node accuracy.
- Multiclass Brier score (lower is better).
- B-phase adaptation steps and A-return recovery steps. These are first threshold crossings using a 12-round rolling window and threshold max(0.50, 0.8 × (1 − noise)); if not reached, latency is recorded as 240.
- Learned top-edge overlap with the known synthetic transition mapping.
- Scaffold integrity.

## Main results

### Accuracy by noise

| Noise | Method | A accuracy | B accuracy | A-return accuracy |
|---:|---|---:|---:|---:|
| 0.05 | memory_only | 0.9492 | 0.4076 | 0.6425 |
| 0.05 | scaffold_memory | 0.9519 | 0.4014 | 0.6498 |
| 0.05 | scaffold_tissue | 0.9516 | 0.3785 | 0.6272 |
| 0.05 | scaffold_only | 0.6372 | 0.0039 | 0.6369 |
| 0.15 | memory_only | 0.8567 | 0.3720 | 0.5833 |
| 0.15 | scaffold_memory | 0.8594 | 0.3658 | 0.5908 |
| 0.15 | scaffold_tissue | 0.8583 | 0.3452 | 0.5706 |
| 0.15 | scaffold_only | 0.5782 | 0.0121 | 0.5795 |
| 0.30 | memory_only | 0.7205 | 0.3196 | 0.4968 |
| 0.30 | scaffold_memory | 0.7233 | 0.3132 | 0.5041 |
| 0.30 | scaffold_tissue | 0.7211 | 0.2961 | 0.4875 |
| 0.30 | scaffold_only | 0.4914 | 0.0248 | 0.4920 |

The B phase is intentionally difficult: the scaffold is arranged around local triads, while B requires cross-triad transitions. Memory adapts, but not instantly. The B accuracy column averages the entire 240-round transition period, including the initial period when the old A trace is still dominant.

### Adaptation and recovery at noise 0.15

| Method | B adaptation steps | A-return recovery steps |
|---|---:|---:|
| memory_only | 138.3 | 79.3 |
| scaffold_memory | 140.3 | 77.1 |
| scaffold_tissue | 146.1 | 82.7 |
| scaffold_only | 240.0 | 240.0 |
| shuffled_memory | 240.0 | 240.0 |
| random_tissue | 240.0 | 240.0 |
| uniform | 240.0 | 240.0 |

The tissue layer is slower than direct memory by about 5.9 rounds for B adaptation and 5.6 rounds for A-return recovery at noise 0.15. Paired differences are statistically clear in this synthetic setup, but their practical magnitude is modest relative to the 240-round phase length.

### Paired comparisons

At noise 0.15:
- `memory_only` versus `scaffold_only`: B accuracy improves by 0.360 (95% CI [0.357, 0.363]); Brier score falls by 0.645 (95% CI [-0.649, -0.642]).
- `shuffled_memory` versus `memory_only`: B accuracy falls by 0.295 (95% CI [-0.310, -0.279]); Brier score worsens by 0.154 (95% CI [0.146, 0.161]).
- `scaffold_tissue` versus `scaffold_memory`: B accuracy is lower by 0.0206 (95% CI [-0.0210, -0.0203]); Brier score worsens by 0.00834 (95% CI [0.00829, 0.00839]).
- `scaffold_tissue` requires 5.87 more rounds to reach the B adaptation threshold and 5.60 more rounds to recover A than `scaffold_memory`.

All comparisons use identical exogenous transition observations for each paired seed/noise stream. The full 90-row comparison table is in `omega_info_16_paired_comparisons.csv`.

### Structural diagnostics

- The fixed scaffold is connected: 12 nodes, 16 undirected edges, no self-loops.
- The top-weighted memory edge matched the synthetic transition mapping at the end of each phase in this controlled design.
- The tissue top-edge overlap also reached 1.0 at the end of each phase.
- These overlap results show that the learned matrices eventually encode the imposed mapping. They do not show that the tissue independently discovered the mapping, because tissue is explicitly driven by memory.

## Hypothesis assessment

| Hypothesis | Result | Qualification |
|---|---|---|
| H1 scaffold remains connected | Pass by construction | Scaffold was not allowed to change. |
| H2 mobile memory helps adapt | Supported | Strong advantage over scaffold-only during B. |
| H3 tissue follows memory with lag | Supported in this model | T is a low-pass copy of memory. |
| H4 shuffled transition associations hurt | Supported | Negative control is substantially worse. |
| H5 tissue outperforms direct memory | Not supported | Tissue is slower and modestly less accurate. |

## Interpretation for Ω / SPACE

This experiment supports keeping the three roles separate:

- **Scaffold:** stable identity, node inventory, and minimum connectivity.
- **Memory:** historical traces that can strengthen, weaken, and reactivate.
- **Tissue:** a slower-changing relational layer that expresses accumulated history as an effective network.

The result argues against making tissue a simple replacement for memory. The tissue layer currently adds inertia: it smooths changes but delays adaptation. This may be useful for stability, but it is a cost, not a free improvement.

## Limitations

1. The transition system is synthetic and deliberately small.
2. The scaffold is fixed; adaptive scaffold reorganization is not tested.
3. Tissue is computed directly from memory with a fixed learning rate. There is no local growth, pruning, independent tissue activity, or emergent tissue formation.
4. There is no autonomous discovery of node boundaries or context classes.
5. The experiment uses a known finite transition mapping to calculate evaluation metrics. Labels are not provided to the learner, but the test remains controlled.
6. The top-edge overlap can be perfect even when average prediction accuracy during a phase is modest, because it is measured only after the full phase.
7. The current scaffold prior is weak. Stronger and adaptive scaffold constraints require separate experiments.

## Decision

Keep the three-layer architecture as a working decomposition, not as a proven law:

`SCAFFOLD → MOBILE MEMORY → TISSUE`

The most important result is not that tissue improves performance; it does not in this prototype. The important result is that a slower tissue-like layer can track and retain learned relational structure while the memory layer adapts faster.

## Next experiment: Ω-INFO-17

Test whether tissue can form from local interactions rather than copying memory:
- scaffold defines available nodes and a minimal connected backbone;
- local co-activation and interaction reinforce tissue edges;
- memory remains a separate trace and can reactivate old edges;
- tissue has its own decay and competition rules;
- compare tissue-from-memory, tissue-from-local-interaction, and no-tissue controls;
- allow scaffold modification only through explicit, separately measured structural events.

The key test is whether a tissue formed through local interaction can retain useful organization after memory traces fade, without freezing obsolete connections.