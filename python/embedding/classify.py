import numpy as np
from itertools import combinations

def load_vectors(path):
    vectors = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip().split(" ")
            if len(parts) < 3: continue
            vectors[parts[0]] = np.asarray(parts[1:], dtype=np.float32)
    return vectors

w2v = load_vectors("glove.subset.100d.txt")
def vec(w): return w2v.get(w)

def build_subspace(pairs, energy=0.95):
    """Ортонормированный базис (rank, d) из разностей известных пар."""
    diffs = [vec(p) - vec(n) for p, n in pairs if vec(p) is not None and vec(n) is not None]
    M = np.vstack(diffs)                             # (k, d)
    _, S, Vt = np.linalg.svd(M, full_matrices=False) # Vt: (k, d) — правые сингулярные векторы
    S2 = S**2
    cumulative = np.cumsum(S2) / S2.sum()
    rank =int(np.searchsorted(cumulative, energy)) + 1
    return Vt[:rank]                                 # (rank, d), строки ортонормированы

gender_pairs = [("woman","man"), ("queen","king"), ("girl","boy"),
                ("princess","prince"), ("mother","father"), ("aunt","uncle"),
                ("bride","groom"), ("actress","actor"), ("wife","husband"),
                ("daughter","son")]
size_pairs   = [("big","small"), ("huge","tiny"), ("large","little"),
                ("tall","short"), ("long","short"), ("wide","narrow"), ("humongous","infinitesimal")]

G = build_subspace(gender_pairs)
S = build_subspace(size_pairs)
print(f"gender rank={G.shape[0]}, size rank={S.shape[0]}")

def dist_to_subspace(v, U):
    #TODO: найти расстояние от вектора v до подпространства U
    return 1.0

test_pairs = [
    ("sister","brother"), ("giant","miniscule"), ("grandma","grandpa")
]

print(f"\n{'pair':<18} {'d_gender':>10} {'d_size':>10} {'class':>8}")
for x, y in test_pairs:
    vx, vy = vec(x), vec(y)
    if vx is None or vy is None: continue
    diff = vy - vx
    norm = np.linalg.norm(diff) + 1e-12
    dg = dist_to_subspace(diff, G) / norm   # нормализовано: 0=параллельно, 1=ортогонально
    ds = dist_to_subspace(diff, S) / norm
    cls = "gender" if dg < ds else "size"
    print(f"{x+'/'+y:<18} {dg:>10.3f} {ds:>10.3f} {cls:>8}")
