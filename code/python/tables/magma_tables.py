# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import ast, json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[3] / 'data'
c = [int(x) for x in json.loads((ROOT / 'R_sym.json').read_text())['coefficients_flat_k_major_d_minor']]
runs = json.loads((ROOT / 'tables_21.json').read_text())['runs']


def projective(vec, p):
    red = [x % p for x in c]
    i0 = next(i for i, x in enumerate(vec) if x)
    s = pow(red[i0], -1, p) * vec[i0] % p
    return [x * s % p for x in red] == vec


for run in runs:
    assert projective(run['flat120'], run['prime']), run['prime']
src = (pathlib.Path(__file__).resolve().parent / 'heldout_1013.py').read_text()
H = ast.literal_eval(re.search(r'^H = (\[.*?\])$', src, re.M).group(1))
assert projective(H, 1013)
print('finite-field tables at', len(runs) + 1, 'primes equal the exact symmetric relation reduced mod p: PASS')
print('M23_MAGMA_TABLES_EXACT_PASS')
