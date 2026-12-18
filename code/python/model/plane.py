# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import re
import sys
from pathlib import Path
import flint
import sympy as sp

sys.set_int_max_str_digits(0)
DATA = Path(__file__).resolve().parents[3] / 'data'
R = flint.fmpz_mpoly_ctx.get(('t', 'u'), 'lex')
t, u = R.gens()
q = t * t + 23
COEFF = {}
G = u ** 23
for j in range(2, 24):
    e = re.search(rf'b\[{j}\]\s*:=\s*(.*?);', (DATA / 'model.txt').read_text()).group(1).replace('^', '**')
    COEFF[j] = eval(e, {'t': t}) * q ** (j - (5 * j) // 23)
    G += COEFF[j] * u ** (23 - j)
Gu = G.derivative('u')
Gt = G.derivative('t')


def univ(p):
    d = p.to_dict()
    cs = [0] * (max(k[0] for k in d) + 1)
    for k, c in d.items():
        cs[k[0]] += int(c)
    return flint.fmpz_poly(cs)


def fiber(p, a):
    cs = [0] * 24
    for (i, b), c in p.to_dict().items():
        if i == a:
            cs[b] += int(c)
    return flint.fmpz_poly(cs)


def adjoint(i):
    T, V = sp.symbols('t v')
    P = sp.Poly(sp.sympify((DATA / f'H{i}.txt').read_text(), locals={'t': T, 'v': V}), V, T)
    rows = {}
    for (b, a), c in P.terms():
        rows[b] = rows.get(b, R.constant(0)) + int(c) * t ** a
    h = R.constant(0)
    for b, cb in rows.items():
        if b <= 18:
            h += cb * q ** (18 - b) * u ** b
        else:
            quo, rem = divmod(cb, q ** (b - 18))
            assert rem == 0
            h += quo * u ** b
    return h


def h84():
    return flint.fmpz_poly([int(v) for v in (DATA / 'h84.txt').read_text().split()])
