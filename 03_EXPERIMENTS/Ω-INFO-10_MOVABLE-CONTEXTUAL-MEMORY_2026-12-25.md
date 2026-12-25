# Ω-INFO-10 — Movable Contextual Memory (pilot)
Date: 2026-12-25
Status: exploratory computational pilot; not a preregistered confirmatory experiment.

## Question
Can a system retain a latent trace of context A while adapting to context B, then reactivate A-specific information when A returns?

## Hypotheses
- H1: Context-indexed dynamic memory reduces the number of learning steps needed to recover A after A→B→A, compared with no memory.
- H2: Context-indexed memory causes less interference during B adaptation than a single context-agnostic global memory.
- H0: Context-indexed memory does not improve recovery speed over no-memory or global-memory controls.
- Negative control: deliberately misassign context labels; this should remove or reverse the benefit.

## Model and fixed parameters
- 24 nodes; undirected candidate-pair universe: 276 pairs.
- Each target organization contains 48 edges.
- A and B are separately sampled, with B selected to minimize overlap with A.
- 60 seeds: 15000–15059.
- Three sequential phases: A1, B, A2.
- Per phase: 160 update steps; each step samples 8 positive and 8 negative pairs.
- Learning rate 0.11; memory decay coefficient 0.12.
- Model state starts from a bounded prior derived from the retrieved memory trace.
- Evaluation every 4 steps. Criterion: edge overlap ≥0.70 for 3 consecutive checkpoints. Reported time is the first checkpoint in that stable run.
- Common random numbers: every method for a seed receives the same random observation stream.

## Conditions
1. no_memory — neutral prior each phase.
2. static_global — one context-agnostic trace continuously blended across phases.
3. dynamic_context — separate A/B traces; inactive traces decay and the current context trace is reinforced.
4. shuffled_context — same memory capacity, but context labels are deliberately swapped at retrieval.
5. oracle — exact target graph prior; upper-bound control only, not a plausible mechanism.

All methods use the same graph size, observation schedule, phase length, and number of candidate edges. Memory mechanisms are engineered and explicit; no method is claimed to discover memory spontaneously.

## Results
Mean steps to stable criterion:

| Method | A1 | B | A2 |
|---|---:|---:|---:|
| no_memory | 8.13 | 8.20 | 8.33 |
| static_global | 8.13 | 16.33 | 8.13 |
| dynamic_context | 8.13 | 8.20 | **4.00** |
| shuffled_context | 8.13 | 16.27 | 16.20 |
| oracle | 4.00 | 4.00 | 4.00 |

All conditions reached final edge overlap 1.00 by the end of each 160-step phase; therefore final overlap is ceiling-saturated and is not the discriminating metric in this pilot.

Paired seed-level comparisons (60 seeds; positive difference means the first listed control took more steps than dynamic_context):
- A2 no_memory − dynamic_context: +4.27 steps; bootstrap 95% CI [4.07, 4.53].
- A2 static_global − dynamic_context: +4.07 steps; bootstrap 95% CI [4.00, 4.20].
- B no_memory − dynamic_context: −0.33 steps; bootstrap 95% CI [−0.80, 0.13]. No clear adaptation penalty or benefit.
- A2 no_memory − shuffled_context: −7.60 steps; bootstrap 95% CI [−8.00, −7.20]. Misassigned context is actively harmful.

## Interpretation
In this deliberately simple model, context-indexed traces support faster reactivation of A after the system has adapted to B. A single global trace interferes with B learning; a shuffled context key is worse. This is consistent with context-sensitive, latent memory being more useful than a single undifferentiated store.

It does NOT establish biological memory, emergent memory, AGI memory, or a general law. The context label is supplied externally; the model does not infer context. Memory traces are engineered from prior phase weights and are not emergent. This pilot tests contextual retention/reactivation, not the full proposed mobility mechanism.

## Limitations and next test
- The threshold is coarse (4-step checkpoints), and final overlap saturates. Increase task difficulty/noise and use finer checkpoints.
- Context identity is an explicit A/B label. Next experiment must infer context from noisy observations rather than receive a perfect label.
- Decay is applied at phase transitions, not continuously at every internal update.
- No cross-context transfer, trace migration, or multiple temporal scales are tested yet.
- Add a delayed A return and variable B duration to measure how latent A memory degrades with time.
- Test partial context cues and ambiguous mixtures of A/B.
- Add a capacity-matched dynamic-memory control with randomized trace updates and an ablation of decay.
- Preserve negative controls and report recovery latency, interference, retention, and false reactivation separately.

## Reproducibility
- Script: omega_info_10.py
- Seed-level recovery-latency matrix: omega_info_10_seed_steps.csv
- Aggregated table: omega_info_10_summary.csv
- The script regenerates the full long-form results CSV and aggregate summary using NumPy and pandas; the committed seed-level matrix preserves the primary per-seed outcome.
