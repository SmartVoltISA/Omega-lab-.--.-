# Ω-I — Experiment 010
**Date:** 2026-12-30  
**Status:** completed exploratory synthetic simulation.

## Question
Can an append-only memory archive distinguish current reliable information, historical information, erroneous records, unresolved contradictions and unknown information—and abstain when it cannot answer?

## Design
Five independent seeds (8100–8104), 40 agents per seed, 50 queries per agent: 200 agents and 10,000 query trials. Each seed had 48 known entities and 168 immutable records: current, superseded, erroneous, and unresolved competing claims for 12 entities. Five equally represented query classes: current, historical, current with erroneous competitor, unresolved contradiction, unknown entity. No record was deleted.

Compared policies:
1. Similarity only: return globally nearest record.
2. Timestamp: similarity plus small recency bonus.
3. Structured status: resolve entity, then status; abstain on known conflicts.
4. Structured + abstention: same, with entity similarity threshold 0.45.

## Overall results
| Policy | Correct action | False confident answer | Wrong answer (all trials) | Stale answer |
|---|---:|---:|---:|---:|
| Similarity only | 19.67% | 40.00% | 40.33% | 13.82% |
| Timestamp | 19.76% | 40.00% | 40.24% | 16.02% |
| Structured status | 82.79% | 14.02% | 2.22% | 0.00% |
| Structured + abstention | **89.80%** | **6.62%** | **2.08%** | **0.00%** |

False confident answer means returning a record for a query whose correct action is abstention (unresolved contradiction or unknown entity). Correct action counts appropriate abstention as correct.

Agent-level bootstrap 95% intervals:
- Structured + abstention correct action: 89.23–90.36%.
- False confident answer: 6.23–7.04%.
- Wrong answer on all trials: 1.79–2.36% (equivalent to 2.98–3.93% of answerable queries).
- Similarity-only correct action: 19.01–20.34%.

## Structured + abstention by query class
| Class | Correct action | Abstention | Wrong answer |
|---|---:|---:|---:|
| Current fact | 93.75% | 2.45% | 3.80% |
| Historical fact | 94.65% | 2.30% | 3.05% |
| Current + erroneous competitor | 93.70% | 2.75% | 3.55% |
| Unresolved contradiction | 98.15% | 98.15% | 0.00% |
| Unknown entity | 68.75% | 68.75% | 0.00% |

Critical weakness: 31.25% of unknown-entity queries still received a confident answer. Open-set recognition is not solved.

## Interpretation
Within this synthetic setup, retaining an archive and controlling access to it are separate engineering problems. Status-aware retrieval plus abstention outperformed raw similarity and a simple recency bonus. Timestamp alone was not enough: newer does not automatically mean more reliable, and an old record may be the correct answer to a historical question.

## SPACE implications
Keep the archive append-only, but separate:
- MEMORY-ARCHIVE: immutable observations/events and provenance.
- MEMORY-STRUCTURE: evolving relations and learned organization.
- MEMORY-STATE: current beliefs, confidence and unresolved conflicts.
- MEMORY-ACCESS: two-stage retrieval: (1) identify entity/claim; (2) resolve version, status, source reliability and contradiction.

Suggested statuses: current, superseded, erroneous, unresolved. Corrections should link to original records rather than silently erase them.

## Limitations
This is a toy vector-retrieval model, not a test of a real LLM, human memory or biological cognition. Synthetic labels and query types are simplified. The 0.45 threshold was fixed, not independently calibrated. Unknowns were random vectors; real unknowns may be semantically close to known facts. The experiment does not establish consciousness, identity or individuality.

## Decision
Keep the append-only archive principle. Do not equate archive retention with indiscriminate retrieval. Implement provenance- and status-aware retrieval with explicit abstention. Next test: held-out calibration with near-neighbor unknowns, conflicting sources, and changing facts.
