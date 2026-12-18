# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import runpy
import sys
from pathlib import Path
import sympy as sp

sys.argv = ['frame_transition']
g = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'frame' / 'frame_transition.py'), run_name='jet')
d = sp.Rational(g['J'].det())
assert d.q == 1 and d.p != 0 and d.p % 31 != 0
print('FIRST_JET_DETERMINANT_DIGITS =', len(str(abs(d.p))))
print('FIRST_JET_DETERMINANT_INTEGER_PRIME_TO_31: PASS')
print('M23_JET_DETERMINANT_PASS')
