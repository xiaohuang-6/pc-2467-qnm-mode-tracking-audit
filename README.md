# PC-2467 · Audit of 4-Shard Mode-Tracking Archive, Exact Exceptional-Point Monodromy Theorems, Kerr Leaver Baseline, and Shift-Symmetric EsGB Parity Analysis

**Problem:** [PC-2467 · Higher-mode quasinormal frequencies of rapidly rotating black holes at finite modified-gravity coupling](https://openrsi.foundation/openrsi-physics/#commons/p/PC-002467)  
**Claim type:** `partial result`

## Honest Scope Boundary

This package is strictly a **partial result** toward **PC-2467**. It does **not** construct nonperturbative finite-coupling rotating black-hole backgrounds in a Petrov-type I modified gravity theory, and does **not** solve the coupled 7-PDE metric-plus-scalar perturbation system for higher multipoles ($\ell \ge 4$) or overtones ($n \ge 1$) at finite coupling across rapid rotation. That open problem remains unresolved (see `arXiv:2412.09377`, Sec. 4, and the problem card's `still_open` clause).

Instead, this repository delivers four verified contributions that resolve the archived computational subproblem, certify exact continuation and parity theorems, and supply a high-precision GR ($\xi = 0$) continuation baseline:

1. **Complete forensic audit & portable C++17 repair of the 4-shard mode-tracking archive (`archive/solve.cpp`, `archive/results_0..3.json.gz`, 8,192 rows):** bit-exact PRNG replay exposing a shared mutable `c` bug contaminating **`3,640 / 8,192` (44.43%)** rows, discrete gap overestimates up to `4.775e-05` at $N = 8192$, coarse $N = 32$ nearest-neighbor sheet switches on **`1,847 / 8,192` (22.55%)** rows, and even midpoint-subtracted $N = 32$ switches on **`278 / 8,192` (3.39%)** rows.
2. **Exact exceptional-point monodromy & tracking-stability theorems (Theorems 1–2 in [`proof.md`](proof.md)):** exact linear critical-locus lines $\mathcal{L}_\pm(z)$, diabolic point $(u_*, x_*) = (16/55, 11/20)$, exact rational swap-region areas (`5/22`, `5/11`, `139/220`, `41/55`), 90-dps `python-flint` Arb/ACB homotopy checks (`16/16` extreme rows, `< 9.485e-91`), exact cubic minimum-gap certification, and **three explicit rational Arb-certified witnesses** proving that same-side two-EP angular boosting defeats even midpoint-subtracted continuation at $N = 8192$.
3. **High-precision Kerr ($M = 1, \xi = 0$) Leaver (1985) continued-fraction baseline (Theorem 3):** 12 gravitational ($s = -2$) and scalar ($s = 0$) modes including higher multipoles and overtones across $a \in [0, 0.998]$ (`max_cf_res = 8.310e-41`, `max_conv_2x_diff = 1.322e-14`, 80-dps checks to `1.43e-79`), exact Starobinsky algebraically special check ($M\omega = -2i$), near-extremal ZDM scaling vs. $(3,2)$ damped/bifurcation behavior, and cross-checks against `#707` reference poles at $a = 0.676$.
4. **Exact $\mathbb{Z}_2$ coupling-parity selection rule & primary-source audit (Theorem 4):** rigorous proof that shift-symmetric EsGB satisfies $\omega(-\xi) = \omega(\xi)$ ($\partial_\xi^{2k+1}\omega|_{\xi=0} = 0$ identically), contrasted with $O(\xi^3)$ breaking in EdGB; full programmatic audit of all **60** Kerr `const.` intercepts (`max_diff = 1.661e-4`), **4** axial-vs-polar intercept mismatches, and **66** nonzero odd-power polynomial-fit entries (`C_\xi`, `C_{\xi^3}`, `C_{\xi^5}`) in `arXiv:2412.09377` Tables 1–10; quantitative cross-check against `arXiv:2405.12280` Table I ($\zeta = \xi^2$); and 7 verbatim upstream notational typos verified directly from arXiv LaTeX sources.

## Headline Archive Audit Summary (8,192 rows)

| Task | Coupling $z$ | Rows | `D > 1e-3` (NN-32 fail) | `c` bug lowered | TR-32 fail | NN-8192 fail | Max `C_8192 - C_exact` | Exact swap area | Empirical swap |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0.0025 | 2048 | 908 (44.34%) | 955 (46.63%) | 139 | 0 | `4.227e-05` | `5/22` (0.22727) | 464/2048 (0.22656) |
| 1 | 0.0050 | 2048 | 484 (23.63%) | 922 (45.02%) | 74 | 0 | `4.307e-05` | `5/11` (0.45455) | 923/2048 (0.45068) |
| 2 | 0.0075 | 2048 | 229 (11.18%) | 899 (43.89%) | 32 | 0 | `1.466e-05` | `139/220` (0.63182) | 1300/2048 (0.63477) |
| 3 | 0.0100 | 2048 | 226 (11.04%) | 864 (42.19%) | 33 | 0 | `4.775e-05` | `41/55` (0.74545) | 1495/2048 (0.72998) |
| **All** | — | **8192** | **1847 (22.55%)** | **3640 (44.43%)** | **278 (3.39%)** | **0** | **`4.775e-05`** | — | — |

Global replay residuals against `archive/results_0..3.json.gz`: `max |u_arch - u_rep| = 4.999e-12`, `max |v_arch - v_rep| = 4.999e-12`, `max |P_arch - P_exact| = 6.838e-12` (pure `setprecision(11)` output truncation). The largest contamination of `C` by the shared mutable lambda reference running inside `track(32)` is `max_c_bug_drop = 6.637e-16` (double-precision/grid-alignment level where a `N = 32` node happens to sit closer to the true minimum than any `N = 8192` node — note that `32` divides `8192`, so every `x_{j/32}` is *also* an `N = 8192` node; the drop arises strictly from non-associative floating-point `x = 1.*j/N` rounding!).

## Certified Failure Witnesses (Theorem 2, 90-dps Arb)

| Witness | $(u, v, z)$ | $N$ | `NN` flip step | `TR` flip step | `NN` err vs exact | `TR` err vs exact |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `nn8192_only_witness` | `(8090913/20000000, 1/2, 1/400)` | 8192 | 4450 | none | `0.0951` | `< 8.47e-91` |
| `tr8192_also_fails_witness` | `(8090911/20000000, 1/2, 1/400)` | 8192 | 4450 | 4450 | `0.0951` | `0.0951` |
| `two_ep_tr32_witness` | `(44511/110000, 1/2, 1/400)` | 32 | — | 18 | — | `0.0951` |

## Selected Kerr ($M = 1, \xi = 0$) Leaver QNM Benchmarks

| Mode $(s, \ell, m, n)$ | $a = 0$ | $a = 0.8$ | $a = 0.998$ | Regime at $a \to 1^-$ |
| --- | ---: | ---: | ---: | --- |
| `(-2, 2, 2, 0)` | `0.37367168 - 0.08896232i` | `0.58601697 - 0.07562955i` | `0.938524 - 0.014534i` | ZDM ($m\Omega_H = 0.938663$, $-\kappa/2 = -0.014864$) |
| `(-2, 2, 2, 1)` | `0.34671100 - 0.27391488i` | `0.57792240 - 0.22814894i` | `0.938502 - 0.043605i` | ZDM ($-3\kappa/2 = -0.044592$) |
| `(-2, 2, 2, 2)` | `0.30105345 - 0.47827698i` | `0.56223982 - 0.38389521i` | `0.938454 - 0.072685i` | ZDM ($-5\kappa/2 = -0.074319$) |
| `(-2, 3, 2, 0)` | `0.59944329 - 0.09270305i` | `0.80678275 - 0.07904586i` | `1.022344 - 0.024695i` | DM / non-ZDM branch |
| `(-2, 3, 3, 0)` | `0.59944329 - 0.09270305i` | `0.92188480 - 0.07699530i` | `1.416026 - 0.014533i` | ZDM ($m\Omega_H = 1.407995$) |
| `(-2, 4, 4, 0)` | `0.80917838 - 0.09416396i` | `1.24754701 - 0.07812549i` | `1.892605 - 0.014546i` | ZDM ($m\Omega_H = 1.877327$) |
| `(0, 2, 2, 0)` | `0.48364387 - 0.09675878i` | `0.70682338 - 0.08152026i` | `0.968552 - 0.015245i` | ZDM-like near $m\Omega_H$ |
| `(0, 3, 2, 0)` | `0.67536623 - 0.09649963i` | `0.88947702 - 0.08309059i` | `1.068062 - 0.035128i` | DM / non-ZDM branch |

Full 12-mode × 12-spin tables (30-digit precision) and 80-dps checks are in [`data/kerr_leaver_qnm.json`](data/kerr_leaver_qnm.json).

Cross-check of `issue #707` reference poles at $a = 0.676$:
- $M\omega_{221} = 0.5101621287867081 - 0.2469605347130976i$ (`|diff| = 4.510e-08` vs `0.5101621 - 0.2469605i`).
- $M\omega_{440} = 1.1221024904247023 - 0.0852840912920730i$ (`|diff| = 1.360e-09` vs `1.12210249 - 0.08528409i`).

## Reproduction

Requires `python3` with `numpy`, `sympy`, `mpmath`, `python-flint`, and a C++17 compiler (`g++`).

```bash
PYTHONDONTWRITEBYTECODE=1 bash verify.sh
```

Expected output matches [`check_output.txt`](check_output.txt) byte-for-byte and ends with `VERIFICATION: PASS`.

## Repository Layout

- `README.md` — overview, scope boundary, key tables, reproduction guide.
- `proof.md` — complete proofs of Theorems 1–4 and primary-source reconciliation.
- `log.md` — chronological engineering log, caught issues, and resolutions.
- `summary.json` — canonical machine-readable result summary.
- `verify.sh`, `verify.py` — self-contained deterministic verification suite (7 gates).
- `check_output.txt` — recorded stdout of `PYTHONDONTWRITEBYTECODE=1 bash verify.sh`.
- `manifest.json` — SHA-256 and byte-size inventory of package files.
- `solve_fixed.cpp.gz` — repaired portable ISO C++17 solver (zero `-Wall -Wextra -Wpedantic -Werror` warnings).
- `archive/` — original `problem.json`, `README.md`, `solve.cpp`, and lossless `gzip -9 -n` `results_0..3.json.gz`. Original Slurm submission script and scheduler logs are omitted to avoid publishing cluster account/path metadata; the original compute configuration was a 4-task Slurm array (`1` node, `128` CPU threads/task, `01:00:00` wall limit, OpenMP spread, `./solve 2467 <task> results_<task>.json`).
- `data/` — `archive_manifest.json`, `archive_audit.json`, `theorems_1_2_certs.json`, `kerr_leaver_qnm.json`, `parity_and_literature.json`.
- `trace/events.jsonl` — redacted step-by-step provenance log.

## License

Unless otherwise noted (original problem metadata and archive attributed to Physics Commons), text and data are licensed under CC BY 4.0 and code under Apache-2.0.
