"""Ω-I Experiment 009 — compact reproducible synthetic memory-retrieval test."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(20261230)
N_AGENTS, N_FACTS, DIM, N_QUERIES = 120, 40, 48, 80
NOISE = 0.22
base = rng.normal(size=(N_FACTS, DIM))
base /= np.linalg.norm(base, axis=1, keepdims=True)

records = []
for fact_id in range(N_FACTS):
    for version in range(3):
        cue = base[fact_id] + 0.08 * rng.normal(size=DIM)
        cue /= np.linalg.norm(cue)
        records.append({
            "fact_id": fact_id, "version": version, "cue": cue,
            "is_current": version == 2,
            "reliability": [0.65, 0.82, 0.95][version],
            "timestamp": version
        })

def retrieve(query, policy):
    sims = np.array([np.dot(r["cue"], query) for r in records])
    if policy == "static":
        score = sims
    elif policy == "timestamp":
        score = sims + np.array([0.025*r["timestamp"] for r in records])
    elif policy == "contradiction":
        score = sims + np.array([0.20 if r["is_current"] else -0.08 for r in records])
    elif policy == "adaptive":
        score = sims + np.array([
            0.10*r["reliability"] + (0.16 if r["is_current"] else -0.04)
            for r in records
        ])
    else:
        raise ValueError(policy)
    return records[int(np.argmax(score))]

rows = []
for agent in range(N_AGENTS):
    for qid in range(N_QUERIES):
        fact_id = int(rng.integers(0, N_FACTS))
        query = base[fact_id] + NOISE*rng.normal(size=DIM)
        query /= np.linalg.norm(query)
        for policy in ["static", "timestamp", "contradiction", "adaptive"]:
            rec = retrieve(query, policy)
            same_fact = rec["fact_id"] == fact_id
            rows.append({
                "agent": agent, "query": qid, "policy": policy,
                "correct_current": same_fact and rec["is_current"],
                "wrong_fact": not same_fact,
                "stale_same_fact": same_fact and not rec["is_current"]
            })

df = pd.DataFrame(rows)
print(df.groupby("policy")[[
    "correct_current", "wrong_fact", "stale_same_fact"
]].mean())
