# (c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Licensed under PolyForm Noncommercial 1.0.0.
# Provided as is, without warranty of any kind; the authors accept no liability for any use.
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


def py(cid, script, marker, *args):
    return (cid, [PY, f'code/python/{script}', *args], marker, None)


FAST = [
    py('C1', 'p31/good_reduction.py', 'M23_P31_GOOD_REDUCTION_INPUTS_PASS'),
    py('C1', 'p31/specialization_units.py', 'M23_SPECIALIZATION_UNITS_VERIFY_PASS'),
    py('C1', 'p31/jet_determinant.py', 'M23_JET_DETERMINANT_PASS'),
    py('C2', 'tables/crt21.py', 'M23_SYMMETRIC_CRT21_VERIFY_PASS'),
    py('C2', 'tables/magma_tables.py', 'M23_MAGMA_TABLES_EXACT_PASS'),
    py('C2', 'tables/heldout_1013.py', 'M23_HELDOUT_P1013_VERIFY_PASS'),
    py('C2', 'tables/common_denominator.py', 'M23_COMMON_DENOMINATOR_133_VERIFY_PASS'),
    py('C2', 'tables/goodframe.py', 'M23_GOODFRAME_PASS'),
    py('C2', 'tables/rref_binding.py', 'M23_RREF_BINDING_PASS'),
    py('C2', 'support/section_profile.py', 'M23_SECTION_PROFILE_PASS'),
    py('C2', 'relation/reconstruct_42.py', 'M23_RECONSTRUCT_42_PASS'),
    py('C3', 'support/band_law.py', 'M23_BAND_LAW_NUMERIC_PASS'),
    py('C3', 'support/forbidden_triangle.py', 'M23_FORBIDDEN_TRIANGLE_PASS'),
    py('C3', 'support/exact_adjoints.py', 'M23_EXACT_ADJOINTS_PASS'),
    py('C4', 'relation/identity_metadata.py', 'M23_IDENTITY_METADATA_PASS'),
    py('C4', 'relation/six_slice.py', 'M23_SIX_SLICE_PASS'),
    py('C5', 'frame/frame_transition.py', 'M23_FRAME_TRANSITION_PASS'),
    py('C5', 'frame/frame_1013.py', 'M23_FRAME_1013_PASS', 'data/R.txt', 'data/table_1013.txt'),
    py('C6', 'ramification/ramification.py', 'M23_RAMIFICATION_STRUCTURE_VERIFY_PASS'),
    py('C7', 'relation/prime_spotcheck.py', 'M23_VIRGIN_PRIME_SPOTCHECK_PASS'),
    py('C7', 'relation/out_of_window.py', 'M23_OUT_OF_WINDOW_SPOTCHECK_PASS'),
    py('C8', 'height/fractional_linear.py', 'M23_GLOBAL_PGL2Q_HEIGHT_MINIMALITY_PASS'),
    py('C8', 'height/lower_height.py', 'M23 LOWER-HEIGHT POLYNOMIAL CERTIFICATE: PASS'),
    py('C9', 'height/bounded_search.py', 'PGL2 SEARCH CERTIFICATE: PASS', '-B', '8'),
    py('C11', 'model/gonality.py', 'M23_GONALITY_PASS', '31'),
    py('C11', 'model/gonality.py', 'M23_GONALITY_PASS', '1013'),
    py('C11', 'model/gonality.py', 'M23_GONALITY_PASS', '100207139'),
]
EXACT = [
    py('C10', 'model/singularities.py', 'M23_SINGULARITIES_PASS'),
    py('C4', 'relation/global_identity.py', 'M23_GLOBAL_IDENTITY_PASS'),
    py('C5', 'frame/compactified_fibers.py', 'M23_COMPACTIFIED_FIBERS_PASS'),
]
NODES = [py('C10', 'model/nodes.py', f'M23_NODES_{w.upper()}_PASS', w, ','.join(map(str, part)))
         for w, n in (('Gt', 23), ('h1', 22), ('h2', 22))
         for part in (range(0, 6), range(6, 12), range(12, 18), range(18, n))]
OTHER = [
    ('C12', ['cargo', 'run', '--release', '-q', '--manifest-path', 'code/rust/Cargo.toml', '--', 'data'], 'M23_RUST_PASS', 'cargo'),
    ('C12', ['gap', '-q', 'code/gap/monodromy.g'], 'M23_GAP_MONODROMY_PASS', 'gap'),
    ('C12', ['gp', '-q', 'code/gp/appendix.gp'], 'M23_PARI_PASS', 'gp'),
    ('C8', ['gp', '-q', 'code/gp/lower_height.gp'], 'g = f2(x+1): PASS', 'gp'),
    ('C11', [PY, 'code/sage/canonical.py', '31'], 'NONHYPERELLIPTIC_PASS', 'sage'),
    ('C12', [PY, 'code/sage/ceiling_stress.py'], 'CEILING_LAW_STRESS', 'sage'),
    ('L', ['lean', 'code/lean/Tetragonal.lean'], None, 'lean'),
]


def available(tool):
    if tool is None:
        return True
    if tool == 'sage':
        return subprocess.run([PY, '-c', 'import sage.all'], capture_output=True).returncode == 0
    return shutil.which(tool) is not None


def run(check):
    cid, argv, marker, tool = check
    if not available(tool):
        return cid, ' '.join(argv), None, 0.0, f'{tool} not found'
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONHASHSEED='0', TERM=os.environ.get('TERM', 'xterm'))
    start = time.monotonic()
    proc = subprocess.run(argv, cwd=ROOT, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    out = proc.stdout + proc.stderr
    ok = proc.returncode == 0 and (marker in out if marker else not out.strip())
    return cid, ' '.join(argv[1:3] if argv[0] == PY else argv), ok, time.monotonic() - start, out


def main():
    suite = sys.argv[1] if len(sys.argv) > 1 else 'all'
    checks = {'fast': FAST, 'exact': EXACT, 'nodes': NODES, 'other': OTHER, 'all': FAST + EXACT + OTHER + NODES}[suite]
    if os.environ.get('M23_SLICE'):
        a, b = map(int, os.environ['M23_SLICE'].split(':'))
        checks = checks[a:b]
    failed = skipped = 0
    with ThreadPoolExecutor(max_workers=int(os.environ.get('M23_WORKERS', '2'))) as pool:
        for cid, name, ok, sec, out in pool.map(run, checks):
            print(f'\n===== {cid} {name} =====')
            print(out.rstrip())
            if ok is None:
                skipped += 1
                print(f'SKIP {name}')
            else:
                print(f'{"PASS" if ok else "FAIL"} {name} ({sec:.1f} s)')
                failed += not ok
    print(f'\nSKIPPED = {skipped}' if skipped else '')
    print('M23_TETRAGONAL_ALL_PASS' if not failed else f'M23_TETRAGONAL_FAILURES = {failed}')
    return 1 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main())
