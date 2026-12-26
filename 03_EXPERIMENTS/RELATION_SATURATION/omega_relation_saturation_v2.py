import numpy as np
import pandas as pd

def run_condition(n_nodes, capacity, seed, steps=5000,
                  reinforcement=0.08, decay=0.002,
                  new_strength=0.10, min_strength=0.015):
    rng = np.random.default_rng(seed)
    edges = {}
    replacements = accepted = rejected = 0
    edge_count_trace = []
    strength_trace = []
    for _ in range(steps):
        for edge in list(edges):
            edges[edge] *= (1.0 - decay)
            if edges[edge] < min_strength:
                del edges[edge]
        a, b = rng.choice(n_nodes, 2, replace=False)
        edge = (min(int(a), int(b)), max(int(a), int(b)))
        if edge in edges:
            edges[edge] = min(1.0, edges[edge] + reinforcement)
        elif len(edges) < capacity:
            edges[edge] = new_strength
            accepted += 1
        else:
            weakest = min(edges, key=edges.get)
            if new_strength > edges[weakest]:
                del edges[weakest]
                edges[edge] = new_strength
                accepted += 1
                replacements += 1
            else:
                rejected += 1
        edge_count_trace.append(len(edges))
        strength_trace.append(np.mean(list(edges.values())) if edges else 0.0)
    degree = np.zeros(n_nodes, dtype=int)
    for a, b in edges:
        degree[a] += 1
        degree[b] += 1
    return {
        'N': n_nodes, 'K': capacity, 'seed': seed,
        'final_edges': len(edges),
        'mean_edges_last_500': float(np.mean(edge_count_trace[-500:])),
        'mean_strength_last_500': float(np.mean(strength_trace[-500:])),
        'final_mean_strength': float(np.mean(list(edges.values()))) if edges else 0.0,
        'degree_mean': float(degree.mean()),
        'degree_sd': float(degree.std()),
        'isolated_nodes': int((degree == 0).sum()),
        'accepted': accepted, 'replacements': replacements, 'rejected': rejected,
    }

if __name__ == '__main__':
    conditions = [(10, 100), (30, 100), (50, 100), (30, 50), (30, 200)]
    rows = [run_condition(n, k, seed)
            for n, k in conditions for seed in range(50)]
    df = pd.DataFrame(rows)
    summary = df.groupby(['N', 'K']).agg(
        runs=('seed', 'count'),
        final_edges=('final_edges', 'mean'),
        mean_edges_last_500=('mean_edges_last_500', 'mean'),
        mean_strength_last_500=('mean_strength_last_500', 'mean'),
        degree_sd=('degree_sd', 'mean'),
        isolated_nodes=('isolated_nodes', 'mean'),
        replacements=('replacements', 'mean'),
        rejected=('rejected', 'mean'),
    ).reset_index()
    print(summary.to_string(index=False, float_format=lambda x: f'{x:.4f}'))
    df.to_csv('omega_relation_saturation_runs.csv', index=False)
    summary.to_csv('omega_relation_saturation_summary.csv', index=False)