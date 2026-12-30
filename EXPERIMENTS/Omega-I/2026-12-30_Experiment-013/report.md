# Ω-I Experiment 013 — Error propagation and provenance

Date: 2026-12-30
Status: Synthetic mechanism test; exploratory, not real-world validation.

## Question
Can one erroneous record contaminate a connected knowledge graph, and does tracking evidence origin prevent repeated relaying of one source from being mistaken for independent confirmation?

## Design
- 100 nodes per graph; undirected random edges with probability 0.045, plus a ring edge for each node.
- 100 independently generated graphs per condition; 8 synchronous propagation rounds.
- Two injection conditions: one erroneous source record, or two erroneous records with distinct source IDs.
- All policies start from the same injected records.

Policies:
1. Naive: a node becomes contaminated if at least one contaminated neighbor exists.
2. Threshold-2: a node becomes contaminated when at least two contaminated neighbors exist. This counts neighbors, not independent origins.
3. Independent-provenance gate: a node becomes contaminated only when evidence from at least two distinct original source IDs reaches it. Relaying the same source does not create a new source ID.

## Results
Mean contaminated nodes across 100 graph seeds:

| Erroneous sources | Round | Naive | Threshold-2 | Provenance gate |
|---:|---:|---:|---:|---:|
| 1 | 1 | 7.56 | 1.00 | 1.00 |
| 1 | 2 | 39.17 | 1.00 | 1.00 |
| 1 | 3 | 90.68 | 1.00 | 1.00 |
| 1 | 4 | 99.87 | 1.00 | 1.00 |
| 1 | 8 | 100.00 | 1.00 | 1.00 |
| 2 | 1 | 14.27 | 2.45 | 2.45 |
| 2 | 2 | 60.81 | 2.75 | 17.17 |
| 2 | 3 | 98.24 | 3.13 | 82.76 |
| 2 | 4 | 100.00 | 3.66 | 99.77 |
| 2 | 8 | 100.00 | 12.22 | 100.00 |

Full step-by-step means are in summary.csv. experiment_013.py reproduces the test.

## Interpretation
- Naive propagation allows one bad record to reach essentially every node within four to five rounds.
- The provenance gate blocks propagation from one origin, even when relayed through many nodes. Many copies are not many independent confirmations.
- Two distinct erroneous origins defeat the simple gate. Once two origins agree, the gate spreads the error rapidly. Provenance counting alone is not a truth detector.
- Threshold-2 slows propagation in the two-source condition, but does not establish independence: two neighbors may simply repeat the same origin.

## Limitations
This is a simplified contagion model. Edges mean “can pass a claim,” not causal or logical entailment. The gate treats distinct source IDs as independent, although real systems must verify independence and provenance quality. No natural-language reasoning, contradiction semantics, source reputation, or correction/rollback phase is represented. These figures are consequences of the specified contagion rules, not predictions about people, LLMs, or SPACE.

## Engineering consequence for Ω / SPACE
A memory record should carry immutable provenance. A relay must preserve original source identity. Distinguish the number of mentions, distinct sources, verified independence, confidence, and current status. Stage candidate changes, check them against independent evidence, then promote. If evidence conflicts, quarantine affected claims and dependent conclusions rather than silently rewriting the archive. Corrections should create new versioned records and preserve prior state for audit.

## Decision
Keep provenance-aware propagation as a candidate design rule, not a proven universal law. Experiment 014 should add source dependence, confidence, explicit correction/rollback, and measure error reach before detection plus valid knowledge unnecessarily quarantined.
