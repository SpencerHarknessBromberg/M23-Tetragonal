# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
from pathlib import Path
from fractions import Fraction as Q
from math import gcd, comb, isqrt
import json, runpy, sympy as sp
HERE = Path(__file__).resolve().parent
BASE = HERE / 'translate_unimodular.py'
G = runpy.run_path(str(BASE))
f = G['f_asc']
g = G['g_asc']
N = G['N']
B = G['HMIN']
assert N == 23 and B == 1938799398
x = sp.symbols('x')
fpoly = sp.Poly(sum((sp.Integer(c) * x ** i for i, c in enumerate(f))), x)
Delta = abs(int(sp.discriminant(fpoly.as_expr(), x)))
R2 = abs(int(sp.resultant(fpoly.as_expr(), sp.diff(fpoly.as_expr(), x, 2), x)))
triple_gcd = gcd(Delta, R2)
assert triple_gcd == 2 ** 44 * 23 ** 23
print('TRIPLE_ROOT_EXCEPTION_GCD = 2^44 * 23^23 PASS')
assert [int(fpoly.eval(r)) % 4 for r in range(4)] == [2, 2, 2, 2]
print('P2_VALUE_VALUATION_ONE_ALL_RESIDUES_MOD4 PASS')
mods = [int(c) % 23 for c in f]
assert mods[0] == 22 and mods[-1] == 1 and all((v == 0 for v in mods[1:-1]))
assert int(fpoly.eval(1)) % 23 ** 2 == 184
assert int(fpoly.diff().eval(1)) % 23 == 0
print('P23_UNIQUE_ROOT_CLASS_VALUE_VALUATION_ONE PASS')
S2 = N * (N + 1) * (2 * N + 1) // 6
rowF2 = (N + 1) * B * B
rowD2 = S2 * B * B
had_sq = rowF2 ** (N - 1) * rowD2 ** N

def iroot(z, k):
    lo, hi = (0, 1)
    while hi ** k <= z:
        hi *= 2
    while hi - lo > 1:
        m = (lo + hi) // 2
        if m ** k <= z:
            lo = m
        else:
            hi = m
    return lo
QMAX = iroot(had_sq // (Delta * Delta), 2 * (N - 1))
assert QMAX == 76032571
assert Delta * Delta * QMAX ** 44 <= had_sq
assert Delta * Delta * (QMAX + 1) ** 44 > had_sq
assert 3 ** 19 > QMAX
assert 23 ** 21 > QMAX
assert 2 ** 44 > QMAX
print('DISCRIMINANT_HADAMARD_QMAX', QMAX, 'PASS')
print('DETERMINANT_SUPPORT_CUTOFF |det| in {1,2} PASS')
COSH = G['COSH_BOUND']
assert COSH == 600000000
BOTTOM = isqrt(2 * COSH - 1)
assert BOTTOM == 34641 and BOTTOM ** 2 < 2 * COSH <= (BOTTOM + 1) ** 2
print('DET2_BOTTOM_ROW_BOUND', BOTTOM, 'PASS')
F_eval = G['F_eval']
small = G['small']
outer = G['outer']
crit = G['crit']
piv = G['piv']
threshold = Q(2 * B, 5 ** N)
for S, O in zip(small, outer):
    for e in (S[0], S[1], O[0], O[1]):
        val = Q(abs(F_eval(e.numerator, e.denominator)), e.denominator ** N)
        assert val > threshold
for Cc in crit:
    V = piv(f, Cc)
    assert V[1] < -threshold or V[0] > threshold
for e in (Q(-8), Q(8)):
    val = Q(abs(F_eval(e.numerator, e.denominator)), e.denominator ** N)
    assert val > 2 * B
fp = fpoly.diff()
assert fp.eval(8) > 0 and fp.eval(-8) > 0 and (fpoly.eval(8) > 2 * B) and (fpoly.eval(-8) < -2 * B)
print('DET2_THUE_REGION_REDUCTION PASS')
cols = set()
aamax = 0
while (aamax + 1) ** N <= 2 * B:
    aamax += 1
assert aamax == 2
for a in range(-aamax, aamax + 1):
    if a and abs(F_eval(a, 0)) <= 2 * B:
        cols.add((a, 0))
for c in range(1, 5):
    for a in range(-8 * c, 8 * c + 1):
        if abs(F_eval(a, c)) <= 2 * B:
            cols.add((a, c))
for c in range(5, BOTTOM + 1):
    for lo, hi in small:
        L = lo * c
        U = hi * c
        amin = L.numerator // L.denominator - 1
        amax = U.numerator // U.denominator + 2
        for a in range(amin, amax + 1):
            if lo <= Q(a, c) <= hi and abs(F_eval(a, c)) <= 2 * B:
                cols.add((a, c))
cols = sorted(cols)
expected_cols = [(-2, 0), (-1, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1)]
assert cols == expected_cols
print('DET2_COLUMN_SOLUTIONS', cols)

def compose(M):
    a, b, c, d = M
    out = [0] * (N + 1)
    for i, fi in enumerate(f):
        if not fi:
            continue
        p1 = [comb(i, k) * a ** k * b ** (i - k) for k in range(i + 1)]
        p2 = [comb(N - i, k) * c ** k * d ** (N - i - k) for k in range(N - i + 1)]
        for k1, v1 in enumerate(p1):
            if not v1:
                continue
            for k2, v2 in enumerate(p2):
                if v2:
                    out[k1 + k2] += fi * v1 * v2
    return out
signed = set()
for a, c in cols:
    signed.add((a, c))
    signed.add((-a, -c))
matrices = []
below = []
equal = []
minH = None
minimizers = []
for a, c in signed:
    for b, d in signed:
        if abs(a * d - b * c) != 2:
            continue
        if gcd(gcd(abs(a), abs(b)), gcd(abs(c), abs(d))) != 1:
            continue
        M = (a, b, c, d)
        raw = compose(M)
        ct = 0
        for z in raw:
            ct = gcd(ct, abs(z))
        assert ct in (1, 2)
        prim = [z // ct for z in raw]
        H = max((abs(z) for z in prim))
        matrices.append((M, ct, H))
        if H < B:
            below.append((M, ct, H))
        if H == B:
            equal.append((M, ct, H))
        if minH is None or H < minH:
            minH = H
            minimizers = [(M, ct, H)]
        elif H == minH:
            minimizers.append((M, ct, H))
assert len(matrices) == 32
assert not below and (not equal)
assert minH == 372261710848
assert all((ct == 2 for _, ct, _ in matrices))
print('DET2_PRIMITIVE_MATRICES_TESTED', len(matrices))
print('DET2_MINIMUM_HEIGHT', minH)
print('DET2_NO_TIE_OR_IMPROVEMENT PASS')
print('M23_GLOBAL_PGL2Q_HEIGHT_MINIMALITY_PASS')
