# Ω-INFO-30 — Boundary-gated Fast/Slow interaction
**Date:** 2026-12-26  
**Status:** Executed synthetic experiment; exploratory, not a biological or cognitive model.

## Question
Does an explicit boundary between continuously adapting FAST and slower replay/consolidation protect the active system from harmful structural updates?

## Design
Four contexts A/B/C/D with distinct linear target mappings; input includes 8 continuous features and a 4-element context indicator. Sequence A → B → C → D → A_return. Each phase has 24 windows of 16 observations. Noise levels 0.05, 0.15, 0.30; 60 independent seeds per level; 180 streams total. FAST uses online SGD. SLOW is periodically trained from a bounded replay buffer. Methods: fast_only; ungated_fusion (50/50 output); always_merge (inject 25% SLOW into FAST at each consolidation); boundary_gate (same 25% candidate injection only when independent validation improves global MSE by >0.001 and no context worsens by >0.008).

## Execution integrity
- 86,400 evaluation rows = 180 streams × 5 phases × 24 windows × 4 methods.
- 5,400 gate decisions = 180 streams × 5 phases × 6 consolidation opportunities.
- Standalone script rerun completed with exit code 0.
- Raw, gate-decision, summary and paired-comparison CSVs matched byte-for-byte on rerun.

## Results: mean context-validation MSE
| Noise | FAST only | Ungated 50/50 | Always merge | Boundary gate |
|---:|---:|---:|---:|---:|
| 0.05 | 0.629606 | 1.200913 | 0.738046 | 0.629585 |
| 0.15 | 0.648158 | 1.234196 | 0.768193 | 0.647965 |
| 0.30 | 0.728091 | 1.306429 | 0.842952 | 0.727914 |

Paired seed-level boundary_gate minus fast_only:
- 0.05: ΔMSE −0.000022, 95% CI [−0.000136, 0.000092], p=0.712
- 0.15: ΔMSE −0.000193, 95% CI [−0.000458, 0.000072], p=0.159
- 0.30: ΔMSE −0.000177, 95% CI [−0.000441, 0.000087], p=0.194

Boundary gate minus always_merge:
- 0.05: ΔMSE −0.108461, 95% CI [−0.114966, −0.101956], p=1.72e−39
- 0.15: ΔMSE −0.120228, 95% CI [−0.127140, −0.113315], p=1.60e−40
- 0.30: ΔMSE −0.115039, 95% CI [−0.121681, −0.108396], p=2.05e−40

Gate acceptance: 3/1800 (0.167%) at noise .05; 9/1800 (0.500%) at .15; 19/1800 (1.056%) at .30.

## Interpretation
1. Unconditional slow-to-fast merging degraded performance.
2. Continuous 50/50 fusion was worse than FAST-only.
3. Validation-gated exchange prevented most harmful slow updates and performed statistically indistinguishably from FAST-only.
4. The gate did not establish a meaningful improvement over FAST-only. It accepted very few candidate changes and mostly preserved the active model.
5. Narrow supported claim: a validation boundary can protect an active learner from unverified slow consolidation in this synthetic setting.

## Limitations
Synthetic contextual linear regression, not a model of biological sleep, emotions, or the brain. Context identity is explicitly present in the input. The gate has independent validation examples for all four contexts, a strong supervisory signal. No autonomous discovery of new structures was tested. No emotional contour was included.

## Decision
Keep the boundary as a protective principle, not yet as a performance-enhancing mechanism. Next improve SLOW candidate quality and test whether a boundary can admit useful structural updates without harming existing capabilities. Only after that add a separate emotional/priority controller.

## Artifact checksums
- Raw CSV SHA-256: `86f6a391f71d9347de6cdb5ec2ed5a69acf4fefaf7196153f44d5a9a93c76ad3`
- Gate decisions CSV SHA-256: `23dd9b5a90196eb8f54db5b35058aa6c3c299f8eab2aa92944fe23794c76b8d6`

## GitHub/archive scope
The script, configuration, report, aggregate summaries, phase summary, gate summary and paired comparisons are committed in this repository. The full 86,400-row raw CSV and 5,400-row gate-decision CSV are included in the accompanying local ZIP archive, but are not committed to GitHub in this pass.
