# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import sys
from plane import G, Gu, Gt, univ, adjoint, h84

which = sys.argv[1]
lams = [int(v) for v in sys.argv[2].split(',')]
h = h84()
P = Gt if which == 'Gt' else adjoint(int(which[1]))
cols = {}
for (a, b), c in P.to_dict().items():
    cols.setdefault(b, {})[a] = int(c)
assert max(cols) == 21 and any(univ(sum(int(c) * G.context().gens()[0] ** a for a, c in cs.items())) % h != 0 for cs in cols.values())
print(f'{which}: u-degree 21 and nonzero over every root of h84: PASS', flush=True)
for lam in lams:
    r = univ(P.resultant(G + lam * Gu, 'u')) % h
    assert r == 0, (which, lam)
    print(f'{which}: h84 divides Res_u({which}, G + {lam} G_u): PASS', flush=True)
print(f'M23_NODES_{which.upper()}_PASS')
