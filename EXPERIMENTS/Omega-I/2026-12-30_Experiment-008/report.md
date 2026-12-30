# Ω-I — Experiment 008
Date: 2026-12-30

## Scope
Two questions were tested:
1. Does a history-dependent structural trace affect responses in two different recurrent architectures?
2. Can a non-deleting, immutable memory archive increase retrieval interference when cues are noisy?

This is a synthetic computational study. It does not establish claims about human memory, consciousness, or production-LLM hallucination.

## 008A — Architecture transfer
Two architectures were tested: dense recurrent tanh with Hebbian-like plasticity, and sparse threshold recurrent with a fixed sparse mask and Hebbian-like plasticity.

| Architecture | n | Mean structural effect | SD | Finite |
|---|---:|---:|---:|---:|
| Dense-tanh | 120 | 0.853454 | 0.125937 | 100% |
| Sparse-threshold | 120 | 2.835688 | 0.505222 | 100% |

The raw effect magnitudes are not directly comparable because the state scales differ. The limited conclusion is that learned structural changes affected later responses in both architectures.

## 008B — Static archive, no deletion
Memories were immutable normalized vectors around class prototypes. Queries were noisy versions of target memories. Retrieval selected the nearest cosine-similarity item. An error means the wrong stored episode was selected; this is a retrieval-error proxy, not a general definition of hallucination.

### Full archive accuracy

| Stored memories | Noise .05 | Noise .15 | Noise .30 |
|---:|---:|---:|---:|
| 25 | 1.000 | 1.000 | 0.866 |
| 50 | 1.000 | 1.000 | 0.820 |
| 100 | 1.000 | 1.000 | 0.762 |
| 200 | 1.000 | 1.000 | 0.626 |
| 400 | 1.000 | 0.998 | 0.618 |
| 600 | 1.000 | 0.998 | 0.508 |

### Full archive versus recent-100 window (target is in the recent window)

| Archive | Noise | Full archive | Recent 100 |
|---:|---:|---:|---:|
| 100 | .15 | 1.000 | 1.000 |
| 100 | .30 | 0.763 | 0.763 |
| 100 | .45 | 0.391 | 0.391 |
| 200 | .15 | 0.999 | 0.999 |
| 200 | .30 | 0.675 | 0.750 |
| 200 | .45 | 0.299 | 0.376 |
| 400 | .15 | 0.999 | 1.000 |
| 400 | .30 | 0.579 | 0.747 |
| 400 | .45 | 0.233 | 0.380 |
| 600 | .15 | 0.999 | 0.999 |
| 600 | .30 | 0.534 | 0.740 |
| 600 | .45 | 0.189 | 0.373 |

## Interpretation
- Keeping every memory does not automatically cause hallucinations. With low-noise cues and a clear retrieval rule, accuracy stayed very high.
- With noisy or ambiguous cues, a larger archive creates more competing candidates and retrieval errors rise.
- A recent-window filter improved retrieval of recent targets under higher noise. It is not universally superior: old memories can matter for long-term tasks.
- The engineering answer is not indiscriminate deletion. Preserve immutable raw records, but separate them from current beliefs and apply provenance, timestamps, confidence, contradiction status, and relevance-aware retrieval.
- Stale memories can contaminate answers if treated as equally current and authoritative. This is one plausible route to hallucination-like errors, not the only route.

## Limits
Synthetic recurrent networks and vector retrieval are not human brains or natural-language LLMs. The architecture test is not proof of a universal invariant. The memory test does not model language generation. More seeds, alternative architectures, retrieval rules, correlated distractors, and contradiction tests are needed.

## SPACE engineering implications
1. Keep raw observations append-only with source, timestamp, and context.
2. Store derived beliefs separately, with confidence and links to supporting observations.
3. Mark beliefs as current, superseded, contradicted, or unresolved; never silently rewrite history.
4. Retrieve using relevance, recency, reliability, and contradiction status.
5. Expose provenance and uncertainty when evidence conflicts.
6. Consolidate summaries while retaining links to immutable source records.

## Conclusion
The experiment supports a narrow claim: immutable memory can preserve history, while an expanding archive can increase retrieval competition under noisy cues. Forgetting is not the only solution; controlled memory status and retrieval are essential.
