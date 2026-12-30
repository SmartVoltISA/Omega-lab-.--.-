# Ω-I — Experiment 011: Unknowns that resemble known memories
**Date:** 2026-12-30  
**Status:** completed synthetic simulation; exploratory.

## Question
Can a memory system reject unknown entities that are semantically very close to known entities? Does a second independent identity/relational signal improve the decision?

## Design
Two synthetic retrieval setups were tested on the same task structure:
- 60 known entities, 48-dimensional single-view identity vectors.
- 10 seeds per setup, 30 agents per seed, 100 queries per agent.
- 15,000 known and 15,000 unknown queries per setup.
- Unknowns were generated around known entities with four controlled similarity bands: very_near, near, medium, far.
- Calibration used seeds 1100–1104 / 2100–2104; evaluation used separate held-out seeds 1105–1109 / 2105–2109.
- The threshold was selected on calibration data to maximize known-query coverage while requiring at least 95% correct entity identification among accepted known queries.

Single-view baseline used one semantic cue. Multi-view used two independent identity channels: known queries matched both; unknown near-neighbors could resemble a known entity in the semantic channel but had an unrelated second channel. This is an intentionally simplified proxy for cross-checking identity against independent relations or attributes.

## Held-out results
| Model | Known coverage | Accuracy on answered known queries | False answer rate on unknown queries | Correct action overall |
|---|---:|---:|---:|---:|
| Single-view + threshold | 99.84% | 50.9% | 97.8% | 51.0% |
| Two-view + threshold | **100.0%** | **100.0%** | **26.85%** | **86.57%** |

Two-view overall correct-action agent bootstrap 95% interval: **86.19–86.97%**.

The single-view threshold selected on calibration was 0.35. Its performance shows that a threshold on one similarity score is not a reliable unknown detector in this setup: unknown near-neighbors can score as highly as known queries. Two-view threshold selected on calibration was 0.44.

## Unknown false-answer rate by similarity band (two-view)
| Band | False answer rate |
|---|---:|
| Far | 2.89% |
| Medium | 11.83% |
| Near | 30.87% |
| Very near | 58.82% |

## Interpretation
A single similarity score cannot reliably establish identity when unknowns can be close to known records. A second independent identity/relational channel sharply improves the result, but does not eliminate the hardest near-neighbor errors. The very-near unknown group remains the failure boundary.

## Engineering implication for SPACE
Do not accept a memory solely because its text or semantic representation is similar to a query. Add independent corroboration:
1. semantic/claim match;
2. entity identity match;
3. independent relational or attribute consistency;
4. provenance/status check;
5. calibrated abstention when evidence is insufficient.

This suggests MEMORY-ACCESS should return not just a nearest record, but an evidence bundle: candidate entity, independent match signals, provenance, status, contradiction state, and confidence. A missing second signal should not be silently treated as agreement.

## Limitations
Synthetic vector model only. The second channel is deliberately informative for known records and mismatched for unknowns; real systems have correlated, incomplete, and sometimes misleading signals. Thresholds were selected on a separate synthetic calibration split, but no real-world calibration was performed. This does not validate an LLM or prove general reasoning ability.

## Decision
Reject single-score similarity thresholding as sufficient unknown detection. Retain multi-signal identity verification and abstention as the next architecture candidate. Next experiment should test correlated/partially missing second signals and adversarial near-neighbor unknowns.
