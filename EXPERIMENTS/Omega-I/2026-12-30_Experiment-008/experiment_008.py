# Python 3; requires numpy and pandas
import numpy as np
import pandas as pd

rng = np.random.default_rng(20261230)
D, T_H, T_P, N_SEEDS, N_HIST = 12, 180, 80, 60, 4
rho = 0.80
symbols = [np.eye(4)[i] * 2 - 0.5 for i in range(4)]
orders = [[0,1,2,3], [0,2,1,3], [0,3,2,1], [1,2,3,0]]

def seq_order(order, reps=12, length=T_H):
    out = []
    for _ in range(reps):
        for k in order:
            out += [symbols[k].copy() for _ in range(4)]
    return out[:length]

def stable(W, limit):
    s = np.linalg.norm(W, 2)
    return W * (limit / s) if s > limit else W

def run_dense(seq, W, U, V):
    x, m, out = np.zeros(D), np.zeros(D), []
    for u in seq:
        x = np.tanh(W @ x + U @ u + V @ m)
        m = rho*m + (1-rho)*x
        out.append(x.copy())
    return np.asarray(out)

def train_dense(seq, W, U, V):
    x, m, Wp = np.zeros(D), np.zeros(D), W.copy()
    for u in seq:
        xn = np.tanh(Wp @ x + U @ u + V @ m)
        Wp = stable(.999*Wp + .010*np.outer(xn, x), .82)
        m = rho*m + (1-rho)*xn
        x = xn
    return Wp

def run_sparse(seq, W, U, V):
    x, m, out = np.zeros(D), np.zeros(D), []
    for u in seq:
        z = W @ x + U @ u + V @ m
        x = np.where(z >= .12, 1., np.where(z <= -.12, -1., 0.))
        m = rho*m + (1-rho)*x
        out.append(x.copy())
    return np.asarray(out)

def train_sparse(seq, W, U, V):
    x, m, Wp = np.zeros(D), np.zeros(D), W.copy()
    mask = np.abs(Wp) > np.quantile(np.abs(Wp), .70)
    Wp *= mask
    for u in seq:
        z = Wp @ x + U @ u + V @ m
        xn = np.where(z >= .12, 1., np.where(z <= -.12, -1., 0.))
        Wp = stable(.999*Wp + .004*np.outer(xn, x)*mask, .90) * mask
        m = rho*m + (1-rho)*xn
        x = xn
    return Wp

def architecture_test():
    rows = []
    probe = seq_order([0,2,1,3], reps=20, length=T_P)
    for seed in range(N_SEEDS):
        W0 = stable(rng.normal(0,.18,(D,D)), .72)
        U0 = rng.normal(0,.28,(D,4))
        V0 = np.eye(D)*.13
        for h in range(N_HIST):
            hist = seq_order(orders[h])
            if seed % 2 == 0:
                Wlearn = train_dense(hist,W0,U0,V0)
                base, learned = run_dense(probe,W0,U0,V0), run_dense(probe,Wlearn,U0,V0)
                arch = "Dense-tanh"
            else:
                Wsp = stable(W0,.72)
                Wlearn = train_sparse(hist,Wsp,U0,V0)
                base, learned = run_sparse(probe,Wsp,U0,V0), run_sparse(probe,Wlearn,U0,V0)
                arch = "Sparse-threshold"
            rows.append({"architecture":arch,"history":h+1,
                         "effect":np.mean(np.linalg.norm(learned-base,axis=1)),
                         "finite":bool(np.isfinite(learned).all())})
    return pd.DataFrame(rows)

def memory_test():
    r = np.random.default_rng(20261230)
    dim, n_items, n_classes = 64, 600, 12
    prototypes = r.normal(size=(n_classes,dim))
    prototypes /= np.linalg.norm(prototypes,axis=1,keepdims=True)
    M = []
    for i in range(n_items):
        v = prototypes[i % n_classes] + .55*r.normal(size=dim)
        M.append(v/np.linalg.norm(v))
    M = np.asarray(M)
    rows = []
    for size in [25,50,100,200,400,600]:
        bank = M[:size]
        for noise in [.05,.15,.30]:
            correct = 0
            for _ in range(500):
                target = int(r.integers(0,size))
                q = bank[target] + noise*r.normal(size=dim)
                q /= np.linalg.norm(q)
                correct += int(np.argmax(bank @ q) == target)
            rows.append({"memory_count":size,"noise":noise,"accuracy":correct/500})
    return pd.DataFrame(rows)


def memory_window_comparison():
    r = np.random.default_rng(20261230)
    dim, n_items, n_classes, window = 64, 600, 12, 100
    prototypes = r.normal(size=(n_classes,dim))
    prototypes /= np.linalg.norm(prototypes,axis=1,keepdims=True)
    M = []
    for i in range(n_items):
        v = prototypes[i % n_classes] + .55*r.normal(size=dim)
        M.append(v/np.linalg.norm(v))
    M = np.asarray(M)
    rows = []
    for size in [100,200,400,600]:
        full = M[:size]
        recent = M[max(0,size-window):size]
        for noise in [.15,.30,.45]:
            full_ok = recent_ok = 0
            for _ in range(1500):
                local = int(r.integers(0,len(recent)))
                target = size-len(recent)+local
                q = M[target] + noise*r.normal(size=dim)
                q /= np.linalg.norm(q)
                full_ok += int(np.argmax(full @ q) == target)
                recent_ok += int(np.argmax(recent @ q) == local)
            rows.append({"archive_size":size,"noise":noise,
                         "full_archive_accuracy":full_ok/1500,
                         "recent_window_accuracy":recent_ok/1500})
    return pd.DataFrame(rows)

if __name__ == "__main__":
    a = architecture_test()
    print(a.groupby("architecture").effect.agg(["count","mean","std"]))
    print("finite share:", a.finite.mean())
    print(memory_test().pivot(index="memory_count",columns="noise",values="accuracy"))
    print(memory_window_comparison().to_string(index=False))
