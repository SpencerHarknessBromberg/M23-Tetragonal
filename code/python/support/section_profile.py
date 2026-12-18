# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import json
import math
import sys
from pathlib import Path
import flint

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'model'))
from plane import G, Gu, adjoint, h84, DATA

M = json.loads((DATA / 'frame_matrix.json').read_text())['primitive_integer_matrix']
A, B = map(int, M[0])
C, D = map(int, M[1])
h1, h2 = adjoint(1), adjoint(2)
assert h1.gcd(h2).is_one()
print('GCD(h1, h2) = 1 over Z[t,u]: PASS')
hA, hB = A * h1 + B * h2, C * h1 + D * h2
for name, h in (('h1', hA), ('h2', hB)):
    vals = [int(v) for v in h.to_dict().values()]
    g = 0
    for v in vals:
        g = math.gcd(g, v)
    counts = [sum(1 for v in vals if (v // g) % p) for p in (1013, 100207139, 100208161)]
    print(f'SYMMETRIC ADJOINT {name}: nonzero slots over Q {sum(1 for v in vals if v)}, at 1013/100207139/100208161 {counts}')
    assert sum(1 for v in vals if v) == 469 and counts[1:] == [469, 469]
    assert counts[0] == (468 if name == 'h1' else 469)
H84 = h84()


def run(p):
    F = flint.nmod_poly

    def polys(P):
        rows = {}
        for (a, b), c in P.to_dict().items():
            rows.setdefault(b, {})[a] = int(c) % p
        out = {}
        for b, cs in rows.items():
            arr = [0] * (max(cs) + 1)
            for a, v in cs.items():
                arr[a] = v
            out[b] = F(arr, p)
        return out

    def at(cp, t0, deg):
        return F([int(cp[b](t0)) if b in cp else 0 for b in range(deg + 1)], p)

    def interp(xs, ys):
        n, c = len(xs), list(ys)
        for k in range(1, n):
            for i in range(n - 1, k - 1, -1):
                c[i] = (c[i] - c[i - 1]) * pow(xs[i] - xs[i - k], -1, p) % p
        P = F([c[n - 1]], p)
        for i in range(n - 2, -1, -1):
            P = P * F([-xs[i] % p, 1], p) + F([c[i]], p)
        return P

    def ratrec(xs, ys, bound):
        P = interp(xs, ys)
        Mx = F([1], p)
        for x in xs:
            Mx = Mx * F([-x % p, 1], p)
        r0, r1, s0, s1 = Mx, P, F([0], p), F([1], p)
        while r1.degree() >= bound:
            qq, rr = divmod(r0, r1)
            r0, r1, s0, s1 = r1, rr, s1, s0 - qq * s1
        g = r1.gcd(s1)
        return r1 // g, s1 // g

    Gc, Guc, Ac, Bc = polys(G), polys(Gu), polys(hA), polys(hB)
    h = F([int(c) % p for c in H84.coeffs()], p)
    qp = F([23 % p, 0, 1], p)
    pts = [x for x in range(2, 4000) if int(h(x)) and (x * x + 23) % p and x % p][:460]
    vals = {'C1': [], 'C2': [], 'w': []}
    for t0 in pts:
        g, gu = at(Gc, t0, 23), at(Guc, t0, 22)
        inv = gu.xgcd(g)[1]
        a, b = at(Ac, t0, 21), at(Bc, t0, 21)
        for k, v in (('C1', a * inv % g), ('C2', b * inv % g), ('w', a * b.xgcd(g)[1] % g)):
            cs = v.coeffs() + [0] * 23
            vals[k].append([int(c) for c in cs[:23]])
    prof = {}
    for k in ('C1', 'C2', 'w'):
        dens, nums, qexp = [], [], []
        for j in range(23):
            ys = [vals[k][i][j] for i in range(len(pts))]
            N, Dn = ratrec(pts[:400], ys[:400], 200)
            assert all((int(N(x)) - y * int(Dn(x))) % p == 0 for x, y in zip(pts[400:], ys[400:]))
            e, DD = 0, Dn
            while DD.degree() > 0 and DD % qp == 0:
                DD, e = DD // qp, e + 1
            qexp.append(e)
            Nv = N * qp ** j
            g = Nv.gcd(Dn)
            nums.append(Nv // g)
            dens.append(Dn // g)
        L = dens[0]
        for Dn in dens[1:]:
            L = L * Dn // L.gcd(Dn)
        prof[k] = (L.degree(), max((N * (L // Dn)).degree() for N, Dn in zip(nums, dens)), qexp)
    return prof


for p in (1013, 100207139, 100208161):
    prof = run(p)
    stair = [j - -(-4 * j // 23) for j in range(23)]
    assert prof['C1'][:2] == (85, 83) and prof['C2'][:2] == (85, 83) and prof['w'][:2] == (88, 88)
    assert prof['w'][2] == stair
    print(f'p={p}: v-basis common denominators C1 85, C2 85, w 88; cleared numerators 83, 83, 88; w staircase q^(j-ceil(4j/23)): PASS')
print('M23_SECTION_PROFILE_PASS')
