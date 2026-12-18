# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import sys
import flint
from plane import G, Gu, Gt, h84

p = int(sys.argv[1]) if len(sys.argv) > 1 else 31
N = flint.nmod_poly
q = N([23 % p, 0, 1], p)


def red(P):
    rows = {}
    for (a, b), c in P.to_dict().items():
        rows.setdefault(b, {})[a] = int(c) % p
    out = {}
    for b, cs in rows.items():
        arr = [0] * (max(cs) + 1)
        for a, v in cs.items():
            arr[a] = v
        out[b] = N(arr, p)
    return out


Gr, Gur, Gtr = red(G), red(Gu), red(Gt)
monos = [(a, j) for j in range(22) for a in range(43 - 2 * j)]
idx = {m: i for i, m in enumerate(monos)}


def ceiling_rows(rho):
    rows = []
    for j in range(22):
        c = max(0, -(-(396 + rho - 19 * j) // 23))
        if c == 0:
            continue
        mod = q ** c
        rem = [N([0] * a + [1], p) % mod for a in range(43 - 2 * j)]
        for k in range(2 * c):
            row = [0] * len(monos)
            for a in range(43 - 2 * j):
                cs = rem[a].coeffs() + [0] * (2 * c)
                row[idx[(a, j)]] = int(cs[k])
            rows.append(row)
    return rows


h = N([int(v) % p for v in h84().coeffs()], p)
assert h.degree() == 84 and h.gcd(h.derivative()).degree() == 0
node_rows, count = [], 0
for f, m in h.factor()[1]:
    d = f.degree()
    ctx = flint.fq_default_ctx(p, d, 'x', modulus=flint.fmpz_mod_poly_ctx(p)([int(v) for v in f.coeffs()]))
    th = ctx.gen()
    P = flint.fq_default_poly_ctx(ctx)

    def ev(cp):
        return P([sum((ctx(int(c)) * th ** i for i, c in enumerate(cp[b].coeffs())), ctx(0)) if b in cp else ctx(0) for b in range(max(cp) + 1)])

    g, gu, gt = ev(Gr), ev(Gur), ev(Gtr)
    w = g.gcd(gu)
    assert w.degree() == 1
    cs = w.coeffs()
    u0 = -cs[0] / cs[1]
    assert gt(u0) == 0
    count += d
    pw_t = [ctx(1)]
    for _ in range(42):
        pw_t.append(pw_t[-1] * th)
    pw_u = [ctx(1)]
    for _ in range(21):
        pw_u.append(pw_u[-1] * u0)
    vals = [(pw_t[a] * pw_u[j]).to_list() + [0] * d for (a, j) in monos]
    for k in range(d):
        node_rows.append([int(v[k]) for v in vals])
assert count == 84
print(f'p={p}: one node over each of the 84 roots of h84, with G_t = 0 there: PASS')


def kernel(rho):
    M = flint.nmod_mat(ceiling_rows(rho) + node_rows, p)
    K, nullity = M.nullspace()
    cols = [[int(K[i, j]) for i in range(K.nrows())] for j in range(nullity)]
    return cols


can = kernel(0)
pen = kernel(1)
assert len(can) == 4 and len(pen) == 2
print(f'p={p}: holomorphic differentials dimension 4; pencil V dimension 2: PASS')
U = flint.fmpz_mod_poly_ctx(p)


def as_rows(vec):
    out = {}
    for i, (a, j) in enumerate(monos):
        if vec[i]:
            out.setdefault(j, {})[a] = vec[i]
    return {j: N([cs.get(a, 0) for a in range(max(cs) + 1)], p) for j, cs in out.items()}


def mul_mod_G(A, B):
    prod = {}
    for i, x in A.items():
        for j, y in B.items():
            prod[i + j] = prod.get(i + j, N([0], p)) + x * y
    for k in range(max(prod), 22, -1):
        if k not in prod:
            continue
        c = prod.pop(k)
        for b, gb in Gr.items():
            if b < 23:
                prod[k - 23 + b] = prod.get(k - 23 + b, N([0], p)) - c * gb
    return prod


Hs = [as_rows(v) for v in can]
keys, rows = [], []
for i in range(4):
    for j in range(i, 4):
        r = mul_mod_G(Hs[i], Hs[j])
        vec = []
        for b in range(23):
            cs = (r[b].coeffs() if b in r else []) + [0] * 90
            vec += [int(c) for c in cs[:90]]
        keys.append((i, j)); rows.append(vec)
M = flint.nmod_mat(rows, p).transpose()
K, nullity = M.nullspace()
assert nullity == 1
c = [int(K[i, 0]) for i in range(10)]
Q = [[0] * 4 for _ in range(4)]
for (i, j), v in zip(keys, c):
    if i == j:
        Q[i][i] = (Q[i][i] + 2 * v) % p
    else:
        Q[i][j] = (Q[i][j] + v) % p; Q[j][i] = (Q[j][i] + v) % p
det = int(flint.nmod_mat(Q, p).det())
square = pow(det, (p - 1) // 2, p) == 1
assert det != 0
print(f'p={p}: one quadric through the canonical curve, rank 4, discriminant class {"square" if square else "nonsquare"}; the curve is not hyperelliptic: PASS')
if not square:
    print(f'p={p}: the rulings are defined only over F_p^2, so the gonality over F_p is 4: PASS')
print('M23_GONALITY_PASS' if (p != 31 or not square) else 'M23_GONALITY_FAIL')
