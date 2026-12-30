# Ω-I / Experiment 009 — Static Past, Retrieval and Contradiction
Date: 2026-12-30

## Question
Does an immutable archive necessarily cause hallucination-like errors if old information is never deleted? We compare four retrieval policies over the same append-only archive.

## Design
- 40 underlying facts.
- Three immutable versions per fact (120 records total).
- Version 0 and 1 are superseded; version 2 is current.
- 120 simulated agents, 80 noisy queries each = 9,600 queries per policy.
- All policies use the exact same archive. No records are deleted.
- Query cue noise SD = 0.22.
- Retrieval policies:
  1. static: similarity only;
  2. timestamp: similarity plus small recency bonus;
  3. contradiction: similarity plus explicit current/superseded status;
  4. adaptive: similarity plus reliability and current-status weighting.

Wrong-current-answer means failure to retrieve the current version of the requested fact. A stale-same-fact result is an obsolete version of the correct fact. Wrong-fact means retrieval of a record belonging to another fact. These are retrieval errors in a synthetic vector model, not natural-language hallucinations.

## Results

| Policy | Queries | Current accuracy | Wrong fact | Stale same fact |
|---|---:|---:|---:|---:|
| Static | 9,600 | 29.64% | 5.45% | 64.92% |
| Timestamp | 9,600 | 46.96% | 5.64% | 47.41% |
| Contradiction-aware | 9,600 | 90.92% | 8.93% | 0.16% |
| Adaptive | 9,600 | 90.36% | 8.83% | 0.80% |

Agent-level bootstrap 95% intervals for current accuracy:
- Static: 28.75–30.53%
- Timestamp: 45.88–48.01%
- Contradiction-aware: 90.31–91.51%
- Adaptive: 89.75–91.00%

## Interpretation
1. An immutable archive does not automatically cause errors. The failure depends on how retrieval interprets old and new records.
2. Similarity-only retrieval frequently selects a stale version of the correct fact.
3. Recency alone helps, but does not resolve contradictions reliably.
4. Explicit supersession/contradiction status and reliability-aware retrieval substantially improve current-fact retrieval in this constructed task.
5. The contradiction-aware and adaptive policies show slightly more wrong-fact retrieval than similarity-only, because the status bonus can make a current record from another fact outrank a stale but semantically closer record. This is a real trade-off, not a result to hide.
6. The best next design should use a two-stage process: first identify the fact/entity, then resolve the current version within that fact's history. Do not apply a global recency bonus blindly.

## Implications for SPACE
Do not delete raw history. Keep an append-only event archive with provenance and timestamps. Separately maintain versioned claims:
- current;
- superseded;
- contradicted;
- unresolved;
- retracted (without deleting the original event).

Retrieval should first resolve the relevant entity/claim, then select its current supported version. If sources conflict, surface the conflict and uncertainty instead of silently merging claims.

## Limitations
- Synthetic vector records are not human memory or a language model.
- The archive has exactly three versions per fact and known status labels; real systems have incomplete, ambiguous and noisy provenance.
- "Hallucination" is not directly measured. We measured stale or incorrect retrieval, a possible contributor to hallucination-like output.
- The experiment does not establish that memory should never be deleted for privacy, safety, legal or storage reasons. It only shows that deletion is not required to address this specific retrieval failure.
- Results are conditional on the chosen cue representation, scoring rules and synthetic data.

## Conclusion
The experiment supports a narrow engineering conclusion: preserve raw history if needed, but never treat all historical records as equally current. Immutable storage must be paired with provenance, version status, contradiction handling, entity-first retrieval and uncertainty reporting.
