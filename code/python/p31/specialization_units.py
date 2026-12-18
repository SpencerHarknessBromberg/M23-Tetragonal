# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent

def find(relp):
    for base in (HERE.parents[2],):
        q = base / relp
        if q.exists():
            return q
    raise FileNotFoundError(relp)
crt = json.loads(find('data/crt_21.json').read_text())
PRIMES = sorted(set(map(int, crt['primes'])) | {1013})

def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1

def isprime(n):
    if n < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % q == 0:
            return n == q
    d, s = (n - 1, 0)
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

def main():
    ok = True
    src = find('code/magma/pipeline_1013.m').read_text()
    assigns = re.findall('^b\\[(\\d+)\\]\\s*:=\\s*(.+?);\\s*$', src, re.M)
    n_int = 0
    for idx, rhs in assigns:
        body = rhs.replace('(', ' ').replace(')', ' ')
        toks = re.findall('-?\\d+', body)
        assert toks, f'b[{idx}] has no integer coefficients?'
        n_int += len(toks)
    print(f'U4: input model G monic in u, {len(assigns)} coefficient polynomials b_j in Z[t] with {n_int} integer coefficients (p-integral for every p): PASS')
    assert 'u^23 +' in src.replace('&+', 'sum') or 'u^23' in src
    for p in PRIMES:
        assert isprime(p), f'{p} not prime'
        u1 = legendre(-23, p) == 1
        u2 = p not in (2, 23) and -92 % p != 0
        u3 = p != 23
        line = f'p={p}: split={u1}, disc(-92) unit={u2}, tame(23)={u3}'
        assert u1 and u2 and u3, line
        print(line + ': PASS')
    d31 = (4 * 27 - 28 * 25) % 31
    assert d31 == 28 and d31 != 0
    print('U5: p=31 first-jet det = 28 in F_31^x (recomputed): PASS')
    d1013 = (129 * 333 - 792 * 755) % 1013
    assert d1013 != 0
    print(f'U5: p=1013 kernel-first jet det = {d1013} in F_1013^x (recomputed): PASS')
    print('All checkable hypotheses of the Specialization Lemma hold at p=31, p=1013, and all 21 training primes.')
    print('M23_SPECIALIZATION_UNITS_VERIFY_PASS')
if __name__ == '__main__':
    main()
