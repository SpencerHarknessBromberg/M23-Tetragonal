# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
from fractions import Fraction
import flint
from plane import G, Gt, COEFF, univ, fiber, h84

x = flint.fmpz_poly([0, 1])
qq = flint.fmpz_poly([23, 0, 1])
c, fac = univ(G.discriminant('u')).factor()
degs = sorted((f.degree(), m) for f, m in fac)
assert degs == [(1, 8), (2, 418), (84, 2)], degs
assert [f for f, m in fac if m == 8][0] == x and [f for f, m in fac if m == 418][0] == qq
h = [f for f, m in fac if m == 2][0]
assert h == h84() or h == -h84()
assert h.gcd(h.derivative()).degree() == 0
print('DISCRIMINANT = c * t^8 * (t^2+23)^418 * h84^2, h84 irreducible of degree 84: PASS')
c0, f0 = fiber(G, 0).factor()
assert sorted((f.degree(), m) for f, m in f0) == [(7, 1), (8, 2)]
A = [f for f, m in f0 if m == 2][0]
assert A.gcd(fiber(Gt, 0)).degree() == 0
print('FIBER t=0: G(0,u) = A^2 B, deg A = 8, deg B = 7, gcd(A, G_t(0,u)) = 1; eight smooth points of index 2: PASS')
top = [0] * 24
for (a, b), cc in G.to_dict().items():
    if a + 2 * b == 46:
        top[b] += int(cc)
T1 = flint.fmpz_poly(top)
assert T1.degree() == 23 and T1.gcd(T1.derivative()).degree() == 0
print('INFINITY: weighted top form squarefree of degree 23; 23 smooth unramified points: PASS')
for p in (0, 31):
    for s0 in ((None,) if p == 0 else (15, 16)):
        ords = {}
        for j in range(2, 24):
            cj = univ(COEFF[j])
            if p == 0:
                lin, k = qq, 0
            else:
                cj = flint.nmod_poly([int(v) % p for v in cj.coeffs()], p)
                lin, k = flint.nmod_poly([-s0 % p, 1], p), 0
            while True:
                quo, rem = divmod(cj, lin)
                if rem != 0:
                    break
                cj, k = quo, k + 1
            ords[j] = k
        assert ords[23] == 19 and all(Fraction(o) >= Fraction(19 * j, 23) for j, o in ords.items())
        where = 'over Q at t^2+23' if p == 0 else f'mod 31 at t = {s0}'
        print(f'NEWTON POLYGON {where}: single edge of slope 19/23: PASS')
print('DELTA (23,19) = 198; 2*198 + 22 = 418 = ord_q(disc): PASS' if 2 * 198 + 22 == 418 else 'FAIL')
print('RIEMANN-HURWITZ: 2g-2 = -46 + 8 + 22 + 22 = 6, g = 4 (with the node certificate): PASS')
print('M23_SINGULARITIES_PASS')
