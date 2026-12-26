# Ω-INFO-26 — Calibrated Detection and Fast-to-Slow Handover

## Design
- Separate calibration and held-out test streams: 30 calibration seeds and 60 test seeds per noise level (0.05, 0.15, 0.30).
- 12-node network, 66 possible undirected edges; observations aggregated into 12-sample windows.
- Sequence: stable A (10 windows), noisy A (8), stable A (8), B/C/D (14 each), return A (14).
- Calibration labels are used only to estimate thresholds. Test controller receives no context labels or schedule.
- Detector threshold: 95th percentile of stable-window novelty.
- Classifier thresholds: midpoint between calibration noise and structural medians for concentration and persistence.
- Controller: 3-window fast acquisition after structural change, then fast-to-slow handover; stable periods consolidate slowly; transient/noise receives a low-rate temporary buffer; uncertain state uses limited updates.
- Fast and slow learners are gated by state; this tests staged update and output allocation, not autonomous topology formation.

## Held-out classification
Confusion counts:
| truth | stable | structural | transient_or_noise | uncertain |
|---|---:|---:|---:|---:|
| stable | 5478 | 0 | 282 | 0 |
| structural | 0 | 6921 | 540 | 99 |
| noise | 5 | 0 | 1429 | 6 |

Noise ground truth maps to controller class transient_or_noise. Semantic accuracy = 93.69%.
Per-class recall: stable 95.10%; structural 91.55%; noise 99.24%.

## Handover diagnostics
Mean switches per stream: noise .05 = 11.00; .15 = 11.03; .30 = 11.83.
Final fast weight is approximately 0.127 at all three noise levels; controller ends in slow mode in all streams.

At the final return-A checkpoint, adaptive precision/recall:
- noise .05: 0.552 / 1.000
- noise .15: 0.545 / 1.000
- noise .30: 0.396 / 1.000

Interpretation: calibrated detection/classification transfers reasonably to held-out seeds for this fixed synthetic schedule. The handover is still too conservative and incurs repeated mode switches. The final A return is treated as stable relative to the initial A reference; this is not episodic retrieval.

## Important comparison limitation
The fast learner is intentionally not updated during stable phases, so its final-A score is not a fair standalone comparator. Paired comparator output is retained as diagnostics, not interpreted as a universal winner/loser ranking.

## Limitations
Only three noise levels and one fixed synthetic schedule are tested. The initial reference is derived from stable A. The calibration and test streams are independent, but the contexts are evaluator-defined. No claim of AGI, biological memory, or universal physical law.
