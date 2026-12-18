# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import re, sys
from pathlib import Path
from sage.all import GF, ZZ, PolynomialRing, matrix, vector, ceil, QQ, Integer

DATA = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / 'data'
p = Integer(sys.argv[1]) if len(sys.argv) > 1 else Integer(31)
F = GF(p)
Rt = PolynomialRing(F, 't'); t = Rt.gen()
Ru = PolynomialRing(Rt, 'u'); u = Ru.gen()
RZ = PolynomialRing(ZZ, 'T'); T = RZ.gen()
q = t**2 + 23
src = (DATA / 'model.txt').read_text()
G = u**23
for j in range(2, 24):
    e = re.search(rf'b\[{j}\]\s*:=\s*(.*?);', src).group(1)
    bj = Rt(RZ(e.replace('t', 'T')))
    G += bj * q**(j - (5 * j) // 23) * u**(23 - j)
Gu = G.derivative(u)
Gt = Ru([c.derivative() for c in G.list()])
h84 = Rt([ZZ(v) for v in (DATA / 'h84.txt').read_text().split()])
assert h84.is_squarefree() and h84.gcd(t * q) == 1
monos = [(a, j) for j in range(22) for a in range(43 - 2 * j)]
N = len(monos)
idx = {m: i for i, m in enumerate(monos)}

def ceiling_rows(rho):
    rows = []
    for j in range(22):
        c = max(0, ceil(QQ(396 + rho - 19 * j) / 23))
        if c == 0:
            continue
        mod = q**c
        deg = 42 - 2 * j
        basis_rem = [(t**a) % mod for a in range(deg + 1)]
        for k in range(2 * c):
            row = [F(0)] * N
            for a in range(deg + 1):
                row[idx[(a, j)]] = basis_rem[a][k]
            rows.append(row)
    return rows

node_rows = []
nodes = 0
for f, m in h84.factor():
    d = f.degree()
    K = GF(p**d, 'x', modulus=f) if d > 1 else F
    th = K.gen() if d > 1 else -f[0] / f[1]
    Ku = PolynomialRing(K, 'U'); U = Ku.gen()
    g = Ku([c(th) for c in G.list()])
    gu = Ku([c(th) for c in Gu.list()])
    gt = Ku([c(th) for c in Gt.list()])
    w = g.gcd(gu)
    assert w.degree() == 1, (d, w.degree())
    u0 = -w[0] / w[1]
    assert gt(u0) == 0
    nodes += d
    vals = {}
    for (a, j) in monos:
        vals[(a, j)] = th**a * u0**j
    for k in range(d):
        row = [F(0)] * N
        for (a, j), v in vals.items():
            row[idx[(a, j)]] = (v.polynomial().list() + [0] * d)[k] if d > 1 else v
        node_rows.append(row)
assert nodes == 84
print(f'p={p}: 84 nodes over F_p-bar found; each fiber has exactly one double root, and G_t vanishes there: PASS')

def kernel(rho):
    M = matrix(F, ceiling_rows(rho) + node_rows)
    return M.right_kernel().basis()

can = kernel(0)
print(f'p={p}: holomorphic differentials (ceiling 396 + 84 node conditions on 484 slots): dimension {len(can)}')
assert len(can) == 4
pen = kernel(1)
print(f'p={p}: pencil V (ceiling 397): dimension {len(pen)}')
assert len(pen) == 2

def poly(vec):
    h = Ru(0)
    for i, (a, j) in enumerate(monos):
        if vec[i]:
            h += vec[i] * t**a * u**j
    return h

H = [poly(v) for v in can]
prods, keys = [], []
for i in range(4):
    for j in range(i, 4):
        r = (H[i] * H[j]) % G
        coeffs = []
        for c in (r.list() + [Rt(0)] * 23)[:23]:
            coeffs += (c.list() + [F(0)] * 90)[:90]
        prods.append(coeffs); keys.append((i, j))
Mq = matrix(F, prods)
rel = Mq.left_kernel().basis()
print(f'p={p}: quadrics through the canonical image: dimension {len(rel)}')
assert len(rel) == 1
c = rel[0]
Q = matrix(F, 4, 4)
for (i, j), v in zip(keys, c):
    if i == j:
        Q[i, i] += 2 * v
    else:
        Q[i, j] += v; Q[j, i] += v
det = Q.det()
print(f'p={p}: canonical quadric rank {Q.rank()}, discriminant {det}, square in F_p: {det.is_square()}')
assert Q.rank() == 4
print('NONHYPERELLIPTIC_PASS')
if not det.is_square():
    print(f'p={p}: rulings defined only over F_p^2; gonality over F_p is 4: PASS')
