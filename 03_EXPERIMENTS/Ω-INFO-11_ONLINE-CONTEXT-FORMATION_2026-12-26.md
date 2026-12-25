# Ω-INFO-11 — Online Context Formation from Interaction Streams
Date: 2026-12-26
Status: completed synthetic simulation. Interpretation is restricted to this model.

## Research question
Can a system form context-indexed memory online from an unlabeled stream, using only the current cue before retrieval and the resulting interaction response afterward?

## Preregistered hypotheses
- H1: Online context memory reduces next-response prediction error relative to no memory and a single global memory when cue distributions are separable.
- H2: A single global memory causes interference when contexts require different responses.
- H3: When two contexts have similar cues but different response patterns, cue-only clustering will tend to merge them; this should expose a limitation of single-label context assignment.
- H4: Increasing cue noise will increase fragmentation and reduce context recovery quality.
- H0: Online context formation does not improve prediction over controls.

## Protocol
- Four latent contexts A, B, C, D. Their labels are hidden from the learner and used only for offline scoring.
- Stream order: A → B → A → C → D → C → A; 50 samples per block.
- 60 seeds (31000–31059) at each of three cue-noise SDs (0.35, 0.65, 1.0): 180 independent streams, 63,000 interaction samples total.
- Cue vectors are four-dimensional. A/B are well separated; C/D are deliberately close in cue space (distance about 0.91) but have different response signatures.
- Causal sequence at every sample: observe cue → retrieve current memory/predict response → observe response → update memory or create a context.
- Online context discovery uses nearest cue prototype and a fixed novelty threshold of 2.7. Prototype and response-memory updates use rate 0.08.
- Controls: no memory (zero prediction) and one global running-average memory.
- Metrics: next-response mean squared error (MSE), adjusted Rand index (ARI) for offline context clustering, and number of discovered contexts.
- No latent labels are passed to the learner. No current response is used to choose a memory before prediction.

## Results
Average MSE by context and noise:

| Cue noise SD | Method | A | B | C | D |
|---:|---|---:|---:|---:|---:|
| 0.35 | Online context | 0.132 | 0.149 | 0.171 | 0.194 |
| 0.35 | Global memory | 0.199 | 0.378 | 0.361 | 0.400 |
| 0.35 | No memory | 0.373 | 0.369 | 0.373 | 0.369 |
| 0.65 | Online context | 0.455 | 0.497 | 0.510 | 0.521 |
| 0.65 | Global memory | 0.506 | 0.680 | 0.662 | 0.703 |
| 0.65 | No memory | 0.672 | 0.665 | 0.674 | 0.668 |
| 1.00 | Online context | 1.262 | 1.441 | 1.361 | 1.420 |
| 1.00 | Global memory | 1.096 | 1.263 | 1.244 | 1.289 |
| 1.00 | No memory | 1.245 | 1.235 | 1.254 | 1.247 |

Context discovery diagnostics:

| Cue noise SD | Mean discovered clusters | Mean ARI |
|---:|---:|---:|
| 0.35 | 3.00 | 0.820 |
| 0.65 | 4.25 | 0.783 |
| 1.00 | 20.08 | 0.312 |

Paired comparisons across 60 seeds (positive MSE reduction means online context memory is better):
- Noise 0.35 vs no memory: +0.2171 MSE, 95% CI [0.2150, 0.2193], p=1.71e-85.
- Noise 0.35 vs global memory: +0.1447, 95% CI [0.1426, 0.1467], p=2.99e-76.
- Noise 0.65 vs no memory: +0.1847, 95% CI [0.1799, 0.1895], p=6.53e-61.
- Noise 0.65 vs global memory: +0.1176, 95% CI [0.1132, 0.1220], p=1.33e-51.
- Noise 1.00 vs no memory: -0.0918, 95% CI [-0.1097, -0.0738], p=1.04e-14.
- Noise 1.00 vs global memory: -0.1485, 95% CI [-0.1652, -0.1318], p=2.17e-25.

## Interpretation
1. In low and moderate noise, online context-indexed memory improves prediction over both controls.
2. At low noise, the algorithm discovers about three contexts, not four. C and D are close in cue space and are merged. This is a real failure mode, not a success to hide.
3. At moderate noise, the mean cluster count rises above four, indicating fragmentation.
4. At high noise, the system creates about twenty clusters and prediction becomes worse than both controls. The novelty threshold mistakes noise for new contexts.
5. A single global memory is consistently vulnerable to interference between contexts.

## What this experiment does NOT establish
- It does not show autonomous semantic understanding or general intelligence.
- The cue and response distributions are engineered.
- The learner has a simple fixed novelty threshold and no true merge/split mechanism.
- Context labels are used only for evaluation, not for learning.
- Memory is explicit and externally represented; this is not emergent biological or self-generated memory.

## Decision
H1 is supported only in separable low-to-moderate noise conditions. H3 and H4 are supported: cue similarity causes merging, while high noise causes fragmentation. A fixed novelty threshold is insufficient.

## Next experiment: Ω-INFO-12
Build a two-stage context system:
- provisional micro-contexts from cues;
- post-interaction evidence updates response signatures;
- merge candidates only when both cue and response signatures are compatible;
- split a context when persistent residuals reveal multiple response regimes;
- uncertainty-aware retrieval that blends or abstains rather than forcing one context;
- compare adaptive merge/split against fixed threshold, global memory, and no memory under equal memory budgets.
