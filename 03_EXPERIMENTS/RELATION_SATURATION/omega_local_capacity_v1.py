import numpy as np
import pandas as pd

def run_condition(n_nodes, degree_cap, seed, steps=3000,
                  reinforcement=0.08, decay=0.002,
                  new_strength=0.10, min_strength=0.015,
                  rewire=False):
    rng = np.random.default_rng(seed)
    weights = {}
    adjacency = [set() for _ in range(n_nodes)]
    degree = np.zeros(n_nodes, dtype=int)
    accepted = rejected = local_removals = 0

    def add_edge(edge, strength):
        weights[edge] = strength
        a, b = edge
        adjacency[a].add(edge); adjacency[b].add(edge)
        degree[a] += 1; degree[b] += 1

    def remove_edge(edge):
        a, b = edge
        del weights[edge]
        adjacency[a].remove(edge); adjacency[b].remove(edge)
        degree[a] -= 1; degree[b] -= 1

    for _ in range(steps):
        for edge in list(weights):
            weights[edge] *= (1.0 - decay)
            if weights[edge] < min_strength:
                remove_edge(edge)
        x, y = map(int, rng.choice(n_nodes, 2, replace=False))
        edge = (min(x, y), max(x, y))
        if edge in weights:
            weights[edge] = min(1.0, weights[edge] + reinforcement)
            continue
        saturated = [node for node in (x, y) if degree[node] >= degree_cap]
        if not saturated:
            add_edge(edge, new_strength)
            accepted += 1
        elif not rewire:
            rejected += 1
        else:
            victims = []
            for node in saturated:
                if not adjacency[node]:
                    victims = []
                    break
                victim = min(adjacency[node], key=lambda item: weights[item])
                if victim not in victims:
                    victims.append(victim)
            if victims:
                for victim in victims:
                    remove_edge(victim)
                    local_removals += 1
                add_edge(edge, new_strength)
                accepted += 1
            else:
                rejected += 1

    strengths = np.fromiter(weights.values(), dtype=float) if weights else np.array([])
    return {
        'N': n_nodes, 'degree_cap': degree_cap, 'rewire': rewire, 'seed': seed,
        'edges': len(weights),
        'mean_strength': float(strengths.mean()) if len(strengths) else 0.0,
        'degree_mean': float(degree.mean()), 'degree_sd': float(degree.std()),
        'isolated_nodes': int((degree == 0).sum()),
        'nodes_at_cap': int((degree == degree_cap).sum()),
        'max_degree_observed': int(degree.max()),
        'accepted': accepted, 'rejected': rejected,
        'local_removals': local_removals,
    }

if __name__ == '__main__':
    rows = [run_condition(30, cap, seed, rewire=rewire)
            for cap in (2, 3, 4, 6)
            for rewire in (False, True)
            for seed in range(20)]
    df = pd.DataFrame(rows)
    summary = df.groupby(['degree_cap', 'rewire']).agg(
        runs=('seed', 'count'),
        edges=('edges', 'mean'),
        mean_strength=('mean_strength', 'mean'),
        degree_mean=('degree_mean', 'mean'),
        degree_sd=('degree_sd', 'mean'),
        isolated_nodes=('isolated_nodes', 'mean'),
        nodes_at_cap=('nodes_at_cap', 'mean'),
        accepted=('accepted', 'mean'),
        rejected=('rejected', 'mean'),
        local_removals=('local_removals', 'mean'),
    ).reset_index()
    print(summary.to_string(index=False, float_format=lambda x: f'{x:.4f}'))
    df.to_csv('omega_local_capacity_runs.csv', index=False)
    summary.to_csv('omega_local_capacity_summary.csv', index=False)