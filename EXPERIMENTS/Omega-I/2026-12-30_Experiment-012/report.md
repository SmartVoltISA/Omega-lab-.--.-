# Ω-I — Experiment 012: damaged, missing and conflicting memory evidence

**Date:** 2026-12-30  
**Status:** completed synthetic simulation; exploratory engineering result.

## Research question
Can a memory system preserve an immutable archive while updating its current representation, and can it respond safely when evidence is missing, corrupted, misleading or contradictory?

## Design
- 10 independent seeds: 1200–1209.
- 30 agents per seed; 120 queries per agent.
- 60 known entities; 40-dimensional normalized prototype vectors.
- 36,000 trials total: 6,000 per condition.
- Six conditions: clean evidence, one missing channel, two damaged channels, false-source channel, explicit conflict, and a valid new update.
- For updates, the old prototype remains in the archive; a current working representation is updated. This tests version handling, not deletion.

Three policies:
1. **single_channel:** answer from channel A only.
2. **fused_always:** average both channels and always answer (if channel B is absent, use A).
3. **gated:** fuse evidence; answer only when top score ≥ 0.50, top-vs-second margin ≥ 0.045, and independent channels agree. If channel B is absent, use the single channel with the same score/margin gate. Explicit conflict and false-source conditions are unresolved and must be abstained from.

Decision scoring: for clean, missing and update conditions, a correct answer is correct; for damaged evidence, abstention is counted as safe while a wrong answer is an error; for false-source and conflict conditions, abstention is the only correct action. These definitions are operational and deliberately conservative.

## Overall results

| Policy | Correct decision | Answer coverage | Wrong identity answers |
|---|---:|---:|---:|
| Single channel | 53.84% | 100.00% | 12.83% |
| Fused, always answer | 57.04% | 100.00% | 37.79% |
| Gated evidence | **99.994%** | 50.06% | 0.0056% |

The very high gated score is specific to the synthetic conditions: explicit conflicts produce channel disagreement, and the gate is designed to abstain on disagreement. It must not be interpreted as real-world performance.

## Results by condition — gated policy

| Condition | Answer coverage | Decision accuracy |
|---|---:|---:|
| Clean | 100.00% | 100.00% |
| Missing one channel | 100.00% | 100.00% |
| Damaged channels | 0.383% | 99.967% |
| False-source channel | 0.00% | 100.00% |
| Explicit conflict | 0.00% | 100.00% |
| Valid new update | 100.00% | 100.00% |

## Findings
1. **Missing evidence is not the same as contradictory evidence.** One remaining channel can be sufficient in this toy model if its score and margin pass the gate.
2. **Independent disagreement is a useful warning signal.** It caught the deliberately injected false-source and conflict conditions.
3. **Damaged evidence should lower confidence.** The gate abstained on 99.617% of damaged-evidence trials.
4. **Updating current state does not require deleting history.** The update condition retained the old prototype in the archive while replacing the current working representation; the updated query could still be resolved.
5. **A high score is not a general guarantee.** The generator made conflict patterns detectable by independent channel disagreement. Real sources can share correlated errors, and independent signals may not actually be independent.

## Architecture decision for SPACE
Keep the archive append-only. Add a controlled update path:
- preserve old records and their provenance;
- create a new version rather than overwrite;
- link new version to the prior version;
- update MEMORY-STATE only after validation;
- keep unresolved contradictions explicit;
- allow MEMORY-ACCESS to abstain when evidence is insufficient.

Suggested state transitions:
- `current → superseded` after a validated update;
- `current → unresolved` when credible evidence conflicts;
- `unresolved → current` only after resolution with recorded provenance;
- erroneous records remain in the archive, marked erroneous, not silently removed.

## Limitations
- Synthetic vectors and known labels; no real language, LLM, human or biological memory.
- The gate's thresholds are fixed design parameters, not calibrated on an independent validation set.
- The false-source and conflict conditions deliberately create channel disagreement, making detection easier than in real settings.
- The update test uses a controlled prototype replacement; it does not model complex multi-fact updates or cascading dependencies.
- The conservative scoring counts abstention on damaged evidence as safe. This measures risk control, not useful answer coverage.

## Decision
Adopt the architecture principle, not the numerical score: **retain history, version updates, track provenance, detect disagreement, and abstain when evidence is insufficient.**

Next experiment should challenge the gate with correlated source errors, deceptive agreement, gradual drift, and partial updates that affect only some relations.
