import itertools, random, json, statistics

OPS = {
    "AND": lambda a, b: a & b,
    "OR": lambda a, b: a | b,
    "XOR": lambda a, b: a ^ b,
}

def truth_table(mask):
    return tuple((mask >> i) & 1 for i in range(4))

def f_eval(tt, a, b):
    return tt[(a << 1) | b]

def pair_output(tt, x, i, j):
    return f_eval(tt, x[i], x[j])

def majority(vals):
    return int(sum(vals) >= len(vals) / 2)

def learn_primitives(rng, n_primitives=5, repeats=3, noise=0.15):
    learned, truth = [], []
    masks = rng.sample([m for m in range(16) if m not in (0, 15)], n_primitives)
    for mask in masks:
        tt = truth_table(mask)
        truth.append(tt)
        estimated = []
        for idx in range(4):
            observations = []
            for _ in range(repeats):
                y = tt[idx]
                if rng.random() < noise:
                    y = 1 - y
                observations.append(y)
            estimated.append(majority(observations))
        learned.append(tuple(estimated))
    return truth, learned

def make_target(rng, primitive_truth, n=6):
    p_idx, q_idx = rng.sample(range(len(primitive_truth)), 2)
    pairs = list(itertools.combinations(range(n), 2))
    p_pair, q_pair = rng.choice(pairs), rng.choice(pairs)
    op_name = rng.choice(list(OPS))
    p, q = primitive_truth[p_idx], primitive_truth[q_idx]
    def target(x):
        a = pair_output(p, x, *p_pair)
        b = pair_output(q, x, *q_pair)
        return OPS[op_name](a, b)
    return target

def synthesize(learned, train, n=6):
    pairs = list(itertools.combinations(range(n), 2))
    candidates = []
    for pi, p in enumerate(learned):
        for qi, q in enumerate(learned):
            for pp in pairs:
                for qp in pairs:
                    for opn, op in OPS.items():
                        pred = tuple(op(pair_output(p, x, *pp),
                                        pair_output(q, x, *qp)) for x, _ in train)
                        errors = sum(a != y for a, (_, y) in zip(pred, train))
                        candidates.append((errors, pi, qi, pp, qp, opn))
    candidates.sort(key=lambda z: z[0])
    _, pi, qi, pp, qp, opn = candidates[0]
    op, p, q = OPS[opn], learned[pi], learned[qi]
    return lambda x: op(pair_output(p, x, *pp), pair_output(q, x, *qp)), candidates[0][0], len(candidates)

def knn_predict(train, x, k=3):
    distances = [(sum(a != b for a, b in zip(z, x)), y) for z, y in train]
    distances.sort(key=lambda z: z[0])
    return majority([y for _, y in distances[:min(k, len(train))]])

def run(seed, noise=0.15, n_target=12):
    rng = random.Random(seed)
    truth, learned = learn_primitives(rng)
    target = make_target(rng, truth)
    allx = list(itertools.product([0, 1], repeat=6))
    rng.shuffle(allx)
    train = [(x, target(x)) for x in allx[:n_target]]
    test = allx[n_target:]
    synth, train_errors, nc = synthesize(learned, train)
    return {
        "synth": sum(synth(x) == target(x) for x in test) / len(test),
        "knn": sum(knn_predict(train, x) == target(x) for x in test) / len(test),
        "majority": sum(majority([y for _, y in train]) == target(x) for x in test) / len(test),
        "train_errors": train_errors, "candidate_count": nc
    }

def run_null(seed, n_target=12):
    rng = random.Random(seed)
    _, learned = learn_primitives(rng)
    allx = list(itertools.product([0, 1], repeat=6))
    rng.shuffle(allx)
    labels = {x: rng.randrange(2) for x in allx}
    train = [(x, labels[x]) for x in allx[:n_target]]
    test = allx[n_target:]
    synth, _, _ = synthesize(learned, train)
    return {
        "synth": sum(synth(x) == labels[x] for x in test) / len(test),
        "knn": sum(knn_predict(train, x) == labels[x] for x in test) / len(test),
        "majority": sum(majority([y for _, y in train]) == labels[x] for x in test) / len(test)
    }

def main():
    n = 40
    rows = [run(20261230 + i) for i in range(n)]
    null_rows = [run_null(990000 + i) for i in range(n)]
    for name, data in (("COMPOSITIONAL", rows), ("RANDOM_NULL", null_rows)):
        print(name)
        for key in ("synth", "knn", "majority"):
            print(key, statistics.mean(r[key] for r in data))
    print("mean_train_errors", statistics.mean(r["train_errors"] for r in rows))
    print("mean_candidates", statistics.mean(r["candidate_count"] for r in rows))

if __name__ == "__main__":
    main()
