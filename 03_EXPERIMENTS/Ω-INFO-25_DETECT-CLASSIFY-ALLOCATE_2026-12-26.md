# Ω-INFO-25 — Detector, Classifier, Allocator

## Design
- 12 nodes; 66 possible undirected edges; four evaluator-only contexts A/B/C/D.
- 60 paired seeds per noise level (25100–25159); noise 0.05, 0.15, 0.30.
- 12-observation windows. Sequence: A stable 12 windows; A noise burst 8; A stable 10; B/C/D 18 each; return A 18.
- Controller receives no context labels or schedule.
- Detector: mean absolute deviation from initial reference > 0.105.
- Classifier: deviation concentration (top 18 edges share) and cosine persistence between consecutive deviation vectors. Final thresholds: concentration 0.60; persistence 0.75.
- Classes: stable, transient_or_noise, structural, uncertain.
- Allocator maps class/confidence to fast/slow output mixture.
- Fast learner eta=0.30, decay=0.08; slow learner eta=0.035, decay=0.003.
- Both learners update in parallel. This tests output coordination, not selective compute allocation.

## Results
Offline audit at 5,040 checkpoints:
- Overall class accuracy 96.45%.
- Stable: 1,864/1,980 correct (94.14%).
- Transient/noise: 357/360 correct (99.17%).
- Structural: 2,640/2,700 correct (97.78%); 52 uncertain, 8 transient/noise.
These are exploratory checkpoint results on the same streams used during threshold adjustment, not an independent held-out benchmark.

At noise 0.15, return-A final checkpoint:
- Adaptive precision 0.6659, recall 1.000.
- Fast precision 0.9254, recall 1.000.
- Slow precision 0.4317, recall 0.9708.
- Fixed dual precision 0.7238, recall 1.000.
Adaptive allocation did not outperform fast-only or fixed dual.

Mean allocator switches per stream: noise 0.05=5.57; 0.15=4.98; 0.30=8.13.

## Interpretation
Detection/classification appears promising in this synthetic setup, but allocation remains weak. The controller retains elevated fast weight after structural transitions and underperforms on return to A.

## Limitations
Thresholds are hand-set and were adjusted after inspecting feature separation; independent calibration and held-out evaluation are required. The initial reference is learned from the first stable A block. Context patterns are synthetic and evaluator-defined. Both learners update continuously. No claim of AGI, biological memory, or universal physical law.
