# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import sys
from sage.all import GF, FunctionField, PolynomialRing, gcd, ceil, QQ, Integer

ell = 1013
F = GF(ell)
K = FunctionField(F, 't'); t = K.gen()
S = PolynomialRing(K, 'U'); U = S.gen()
roots = [r for r in F if r**2 + 23 == 0]
q = t**2 + 23
cases = 0
PRIMES = (3, 5, 7, 11) if 'full' in sys.argv else (3, 5, 7)
for p in PRIMES:
    for a in [a for a in range(1, p + 3) if gcd(a, p) == 1]:
        for w in (K(1), t):
            L = K.extension(U**p - q**a * w, 'u'); u = L.gen()
            V, fromV, toV = L.space_of_holomorphic_differentials()
            O = L.maximal_order()
            places = []
            for r in roots:
                Pk = K.maximal_order().ideal(t - r).place()
                ups = [Q for Q in L.places_above(Pk)] if hasattr(L, 'places_above') else None
                places.append(ups)
            for v in V.basis():
                eta = fromV(v)
                f = eta / L(t).differential() if hasattr(eta, '__truediv__') else None
                h = L(f) * p * u**(p - 1)
                coeffs = h.list()
                for r, ups in zip(roots, places):
                    assert len(ups) == 1
                    P = ups[0]
                    vu = u.valuation(P)
                    assert vu == a
                    rho = eta.valuation(P)
                    terms = []
                    for j, c in enumerate(coeffs):
                        if c == 0:
                            continue
                        num, den = c.numerator(), c.denominator()
                        m = 0
                        lin = num.parent()(num.parent().gen() - r)
                        while num % lin == 0:
                            num //= lin; m += 1
                        while den % lin == 0:
                            den //= lin; m -= 1
                        terms.append((j, m, p * m + a * j))
                    C = (p - 1) * (a - 1) + rho
                    assert all(m >= ceil(QQ(C - a * j) / p) for j, m, _ in terms), (p, a, w, terms, rho)
                    assert min(val for _, _, val in terms) == C, (p, a, w, terms, rho)
                    assert len({val for _, _, val in terms}) == len(terms)
                    cases += 1
print('CEILING_LAW_STRESS cases =', cases, ': distinct term valuations, ceiling holds, minimum attains (p-1)(a-1)+rho: PASS')
