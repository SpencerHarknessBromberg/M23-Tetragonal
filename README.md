# Exact Tetragonal Coordinates for the Genus-4 M23 Quotient

Spencer Harkness Bromberg and Alexander Xavier Bromberg

The paper is in `paper/`. The code in `code/` checks every computation the paper uses, from the data in `data/`, in Python, Lean, Rust, GAP, PARI/GP and Sage; the Magma sources that produced the finite-field tables are in `code/magma/`, and `code/python/tables/magma_tables.py` checks each table against the exact relation reduced mod p.

## Run

Python 3.10 or later, SymPy 1.14.0 and python-flint 0.9.0 are required. Lean 4.19, Rust (cargo), GAP 4.12, PARI/GP 2.15 or later and Sage (or the passagemath packages) are optional; the runner checks each one that is installed.

```sh
python3 -m pip install -r requirements.txt
./run.sh fast     # Python certificates, under one minute
./run.sh exact    # 971-point identity, 1013-fiber sweep, singularities
./run.sh other    # Rust, GAP, PARI/GP, Sage and Lean
./run.sh nodes    # node resultants of Propositions 6.1 and 8.2, about twenty minutes on two cores
./run.sh          # everything
```

The run ends with `M23_TETRAGONAL_ALL_PASS`. `M23_WORKERS`, `M23_IDENTITY_WORKERS` and `M23_FIBER_WORKERS` set the number of parallel workers.

## Certificates

| ID | Paper result | Code |
|---|---|---|
| C1 | Lemma 3.1, Proposition 3.3 | `code/python/p31/`, `code/magma/p31.m` |
| C2 | Sections 4 and 6; arithmetic-frame candidates | `code/python/tables/`, `support/section_profile.py`, `relation/reconstruct_42.py` |
| C3 | Proposition 7.1, Corollary 7.3 | `code/python/support/` |
| C4 | Theorem 8.1, Proposition 8.5 | `code/python/relation/global_identity.py`, `identity_metadata.py`, `six_slice.py` |
| C5 | Proposition 3.5, Theorem 8.3 | `code/python/frame/` |
| C6 | Proposition 3.5, Theorem 3.6 | `code/python/ramification/` |
| C7 | Theorems 8.1 and 8.3 | `code/python/relation/prime_spotcheck.py`, `out_of_window.py` |
| C8 | Appendix A | `code/python/height/`, `code/gp/` |
| C9 | Appendix A, bounded search | `code/python/height/bounded_search.py` |
| C10 | Propositions 6.1 and 8.2 | `code/python/model/singularities.py`, `nodes.py` |
| C11 | Theorem 2.1, Proposition 3.3 | `code/python/model/gonality.py`, `code/sage/canonical.py` |
| C12 | Theorems 8.1 and 8.3, Proposition 9.1, Appendix A | `code/rust/`, `code/gap/`, `code/gp/appendix.gp`, `code/sage/ceiling_stress.py` |

`code/lean/Tetragonal.lean` checks the finite arithmetic: the ceiling table, slot counts, Newton polygon and delta counts, quadric discriminant classes, the Nielsen count, the CRT modulus size and the integer inequalities of Appendix A.

## Data

`model.txt` integral model b[2..23]; `H1.txt`, `H2.txt` exact adjoints; `R.json`, `R.txt` arithmetic-frame relation R(T,Z); `frame_matrix.json`, `R_sym.json` frame matrix and symmetric relation; `tables_21.json`, `crt_21.json`, `table_1013.txt` finite-field tables; `goodframe_rows.json` fifteen-prime good-frame rows; `p31.json` inputs at p = 31; `h84.txt` the degree-84 discriminant factor; `height_polys.json`, `root_centers.json` Appendix A inputs.

## License

(c) 2026 Spencer Harkness Bromberg and Alexander Xavier Bromberg. Paper licensed under CC BY-NC 4.0; code licensed under PolyForm Noncommercial 1.0.0. Provided as is, without warranty of any kind; the authors accept no liability for any use. Additional terms: [Legal Terms](https://spencerharknessbromberg.dad/legal).
