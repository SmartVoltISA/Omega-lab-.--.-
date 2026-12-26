# Ω-INFO-27 — Quality-Based Fast-to-Slow Handover

## Design
- 12 nodes, 66 possible undirected edges; synthetic contexts A/B/C/D.
- Calibration: 40 independent stationary streams per noise level, 50 windows each; first 20 train slow learner, next 30 calibrate residual distribution.
- Test: 60 held-out seeds per noise level; noise 0.05, 0.15, 0.30; total 180 streams.
- Both learners receive 20-window A warm-up. Test sequence B → C → D → A, 30 windows each.
- Fast learner eta=.35, decay=.08; slow learner eta=.055, decay=.002.
- Quality gate hands over after 3 consecutive windows with slow residual <= independent stationary q95. It reopens fast after 2 consecutive windows where fast error + .005 < slow error and slow error > 1.25*q95.
- Fixed-time comparator uses fast for first 4 windows of each context, then slow. Both learners update continuously.
- Context labels and sequence are evaluator-only; controller sees residuals only.

## Calibration
| Noise | Slow residual q95 | Mean residual | SD | Calibration samples |
|---:|---:|---:|---:|---:|
| .05 | .095136 | .075152 | .010840 | 1200 |
| .15 | .109218 | .088030 | .011912 | 1200 |
| .30 | .127672 | .105177 | .012800 | 1200 |

## Mean precision / recall across all test windows
| Noise | Quality gate P/R | Fast P/R | Fixed timer P/R | Slow P/R | Fixed dual P/R |
|---:|---:|---:|---:|---:|---:|
| .05 | .9334 / .9675 | .9358 / .9701 | .6000 / .9643 | .5472 / .8780 | .7718 / .9608 |
| .15 | .8493 / .9533 | .9080 / .9701 | .5411 / .9688 | .5026 / .9007 | .7043 / .9652 |
| .30 | .4659 / .9683 | .5348 / .9751 | .3830 / .9749 | .3710 / .9526 | .4287 / .9732 |

## Handover timing
Mean first handover window by noise and context:
- Noise .05: B 26.6, C 29.4, D 29.6, A return 28.7.
- Noise .15: B 23.0, C 27.4, D 27.6, A return 26.4.
- Noise .30: B 17.5, C 21.0, D 20.7, A return 18.8.
The gate therefore tends to hand over late in a 30-window context.

## Strict readiness audit
A stricter candidate rule required slow residual <= calibrated q95 AND slow residual at least .005 lower than fast residual for 3 consecutive windows:
| Noise | Stream-phase cases | Cases allowing handover | Rate |
|---:|---:|---:|---:|
| .05 | 240 | 0 | 0.0% |
| .15 | 240 | 1 | 0.42% |
| .30 | 240 | 108 | 45.0% |

## Decision
The absolute residual gate improves markedly over the arbitrary fixed timer, but does not outperform fast-only. Its threshold measures proximity to the slow learner's stationary observation-fit range, not readiness to preserve structural accuracy. The stricter comparative criterion almost never authorizes handover at low and medium noise.

Do not adopt this controller in SPACE/Ω architecture. Keep it experimental. Next test must separate observation fit, predictive quality, and structural fidelity, and require a held-out predictive advantage before transfer.

## Limitations
Synthetic evaluator-defined contexts; one context family and fixed schedule; both learners update in parallel; no exclusive compute allocation or emergent topology learning. Not evidence of AGI, biological memory, or a universal physical law.
