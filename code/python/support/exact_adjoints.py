# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import pathlib
import sympy as sp
BASE = pathlib.Path(__file__).resolve().parents[3] / 'data'
T, V = sp.symbols('t v')
q = sp.Poly(T ** 2 + 23, T, domain=sp.ZZ)

def load(name):
    e = sp.sympify((BASE / name).read_text(), locals={'t': T, 'v': V})
    return sp.Poly(e, V, domain=sp.ZZ[T])

def qdigits(c):
    out = []
    c = sp.Poly(c, T, domain=sp.ZZ)
    while not c.is_zero:
        quo, rem = sp.div(c, q, domain=sp.QQ)
        rem = sp.Poly(rem, T, domain=sp.QQ)
        e = rem.nth(0)
        f = rem.nth(1) if rem.degree() >= 1 else 0
        assert e == int(e) and f == int(f)
        out.append((int(e), int(f)))
        c = sp.Poly(quo, T, domain=sp.QQ)
    return out
ok_all = True
for name in ('H1.txt', 'H2.txt'):
    H = load(name)
    label = name.split('.')[0]
    degv = H.degree()
    degt = max((sp.Poly(H.nth(j), T).degree() for j in range(degv + 1)))
    assert degv <= 21 and degt <= 6, (degv, degt)
    print(f'{label} A: deg_v = {degv} <= 21, deg_t = {degt} <= 6: PASS')
    caps_even = {0: 4, 1: 10, 2: 15, 3: 21}
    caps_odd = {0: 4, 1: 10, 2: 15}
    maxc = 0
    for j in range(degv + 1):
        cj = sp.Poly(H.nth(j), T, domain=sp.ZZ)
        if cj.is_zero:
            continue
        maxc = max(maxc, max((abs(int(x)) for x in cj.all_coeffs())))
        for s, (e, f) in enumerate(qdigits(cj)):
            if e != 0:
                assert s in caps_even and j <= caps_even[s], (label, 'even digit outside band', j, s)
            if f != 0:
                assert s in caps_odd and j <= caps_odd[s], (label, 'odd digit outside band', j, s)
    print(f'{label} B: seven-band caps (4,10,15,21|4,10,15): PASS (max |coeff| = {len(str(maxc))} digits)')
    top_expected = list(range(42, -2, -2))
    a = []
    for j in range(22):
        cj = sp.Poly(H.nth(j) if j <= degv else 0, T, domain=sp.ZZ)
        if j <= 18:
            aj = cj * q ** (18 - j)
        else:
            quo, rem = sp.div(cj, q ** (j - 18), domain=sp.QQ)
            assert sp.Poly(rem, T).is_zero, (label, j, 'not divisible')
            aj = sp.Poly(quo, T, domain=sp.ZZ)
        a.append(aj)
        assert aj.is_zero or aj.degree() <= 42 - 2 * j, (label, j, aj.degree())
    tops = [aj.degree() if not aj.is_zero else -1 for aj in a]
    assert tops == top_expected[:22], tops
    print(f'{label} C: polynomial u-form, deg_t a_j = 42-2j exactly (top degrees [42,40,...,0]): PASS')
    nz = 0
    zero_slots = []
    for j in range(22):
        co = a[j].all_coeffs()[::-1] if not a[j].is_zero else []
        for k in range(43 - 2 * j):
            v = co[k] if k < len(co) else 0
            if v != 0:
                nz += 1
            else:
                zero_slots.append((j, k))
    forb = sorted(((j, k) for j in range(16, 22) for k in range(1, 43 - 2 * j, 2)))
    zs = set(zero_slots)
    assert set(forb) <= zs, 'a forbidden slot is nonzero'
    extra = sorted(zs - set(forb))
    print(f'{label} D: all 15 forbidden odd-triangle slots vanish; {nz}/484 nonzero ({len(extra)} incidental zeros beyond the triangle): PASS')
print('M23_EXACT_ADJOINTS_PASS')
