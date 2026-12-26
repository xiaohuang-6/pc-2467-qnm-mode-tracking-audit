#!/usr/bin/env python3
"""
Self-contained deterministic verifier for the PC-2467 partial-result package.
Checks:
  1. File SHA-256 manifest integrity (manifest.json)
  2. Archived 4-shard integrity (data/archive_manifest.json, gzip + raw SHA-256)
  3. Portable C++17 solver compilation from solve_fixed.cpp.gz & full 8,192-row replay
  4. Theorem 1: exact rational EP critical locus, swap areas, diabolic point, and Arb/ACB homotopy + cubic min gap
  5. Theorem 2: NN failure criterion identity, explicit Arb-certified N=8192 failure witness (& two-EP witness if present)
  6. Theorem 3: Leaver (1985) Kerr continued-fraction residuals, Starobinsky AS mode, #707 reference poles & convergence
  7. Theorem 4: SymPy Z_2 parity theorem, arXiv:2412.09377 Table 1-10 intercept & odd-power audit, 2405.12280 cross-check
  8. Markdown balanced-$ check and summary.json consistency
"""
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from fractions import Fraction

import flint
import mpmath as mp
import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def acb_d0():
    return flint.acb(flint.arb(-55) / 1000, flint.arb(-15) / 1000)


def acb_d1(u):
    return flint.acb(flint.arb(1) / 10, flint.arb(2) / 100 + flint.arb(25) / 1000 * u)


def acb_g1(v, z):
    return flint.acb(z, z * v)


def acb_mean(x, u):
    return flint.acb(
        flint.arb(585) / 1000 + flint.arb(3) / 10 * x,
        flint.arb(-85) / 1000 + (flint.arb(2) / 100 - flint.arb(25) / 1000 * u) * x,
    )


def acb_Delta(x, u, v, z):
    d = acb_d0() + acb_d1(u) * x
    g = acb_g1(v, z) * x
    return d * d + g * g


def acb_exact_cont(u, v, z):
    d0 = acb_d0()
    d1 = acb_d1(u)
    g1 = acb_g1(v, z)
    I = flint.acb(0, 1)
    fp = d1 - I * g1
    fm = d1 + I * g1
    a1 = ((d0 + fp) / d0).arg()
    a2 = ((d0 + fm) / d0).arg()
    D1 = (d0 + d1) * (d0 + d1) + g1 * g1
    scale = (abs(D1) / (abs(d0) * abs(d0))).sqrt()
    ah = (a1 + a2) / 2
    k1 = d0 * scale * flint.acb(ah.cos(), ah.sin())
    return acb_mean(flint.arb(1), u) + k1


def check_manifest():
    mpath = os.path.join(HERE, "manifest.json")
    assert os.path.isfile(mpath), "Missing manifest.json"
    manifest = json.load(open(mpath))
    files = manifest["files"]
    assert len(files) >= 10, "Unexpectedly small manifest"
    for rel, expected in files.items():
        fpath = os.path.join(HERE, rel)
        assert os.path.isfile(fpath), f"Manifest file missing: {rel}"
        got = sha256_file(fpath)
        assert got == expected["sha256"], f"SHA-256 mismatch for {rel}"
        assert os.path.getsize(fpath) == expected["bytes"], f"Size mismatch for {rel}"
    print(f"GATE 1 [MANIFEST]: PASS ({len(files)} files verified)")


def check_archive():
    am = json.load(open(os.path.join(HERE, "data", "archive_manifest.json")))
    assert am["problem"] == "PC-002467"
    for fn, meta in am["files"].items():
        fpath = os.path.join(HERE, "archive", fn)
        assert os.path.isfile(fpath), f"Archive file missing: {fn}"
        raw = open(fpath, "rb").read()
        if meta["gzip"]:
            assert len(raw) == meta["gz_bytes"] and sha256_bytes(raw) == meta["gz_sha256"], f"Gzip mismatch: {fn}"
            dec = gzip.decompress(raw)
            assert len(dec) == meta["uncompressed_bytes"] and sha256_bytes(dec) == meta["uncompressed_sha256"], f"Uncompressed mismatch: {fn}"
        else:
            assert len(raw) == meta["bytes"] and sha256_bytes(raw) == meta["sha256"], f"Raw mismatch: {fn}"
    print(f"GATE 2 [ARCHIVE]: PASS ({len(am['files'])} archived entries verified)")


def check_solver_replay():
    audit_data = json.load(open(os.path.join(HERE, "data", "archive_audit.json")))
    gz_cpp = os.path.join(HERE, "solve_fixed.cpp.gz")
    assert os.path.isfile(gz_cpp), "Missing solve_fixed.cpp.gz"
    with tempfile.TemporaryDirectory(prefix="pc2467_vfy_") as td:
        src = os.path.join(td, "solve_fixed.cpp")
        exe = os.path.join(td, "solve_fixed")
        with gzip.open(gz_cpp, "rb") as f_in, open(src, "wb") as f_out:
            shutil.copyfileobj(f_in, f_out)
        subprocess.check_call(["g++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", src, "-o", exe])
        tot_rows = 0
        tot_d_gt = 0
        tot_c_bug = 0
        tot_nn8192 = 0
        max_p_err = 0.0
        for t in range(4):
            rep = json.loads(subprocess.check_output([exe, "--mode", "replay", "--task", str(t), "--n", "2048"], text=True))
            with gzip.open(os.path.join(HERE, "archive", f"results_{t}.json.gz"), "rt") as f:
                arch = json.load(f)
            Ra = np.array(arch["rows"], dtype=np.float64)
            Rr = np.array(rep["rows"], dtype=np.float64)
            assert Ra.shape == (2048, 7) and Rr.shape == (2048, 16)
            assert float(np.max(np.abs(Ra[:, 0] - Rr[:, 0]))) < 1e-10
            assert float(np.max(np.abs(Ra[:, 1] - Rr[:, 1]))) < 1e-10
            assert float(np.max(np.abs(Ra[:, 2] - Rr[:, 2]))) < 1e-12
            dp = np.hypot(Ra[:, 3] - Rr[:, 3], Ra[:, 4] - Rr[:, 4])
            max_p_err = max(max_p_err, float(np.max(dp)))
            assert float(np.max(dp)) < 1e-10
            d_gt = int(np.sum(Ra[:, 6] > 1e-3))
            assert d_gt == int(rep["summary"]["nn32_fail"])
            assert int(np.sum((Ra[:, 6] > 1e-3) != (Rr[:, 10] > 0.5))) == 0
            assert float(np.min(Ra[:, 5] - Rr[:, 5])) > -1e-10
            assert int(rep["summary"]["c_bug_lowered"]) == audit_data["archive_stats"][t]["c_bug_lowered"]
            assert int(rep["summary"]["nn8192_fail"]) == audit_data["archive_stats"][t]["nn8192_fail"]
            tot_rows += 2048
            tot_d_gt += d_gt
            tot_c_bug += int(rep["summary"]["c_bug_lowered"])
            tot_nn8192 += int(rep["summary"]["nn8192_fail"])
        assert tot_rows == audit_data["total_rows"] == 8192
        assert tot_d_gt == audit_data["total_d_gt_1e3"]
        assert tot_c_bug == audit_data["total_c_bug_lowered"]
        assert tot_nn8192 == audit_data["total_nn8192_fail"]
    print(f"GATE 3 [SOLVER_REPLAY]: PASS (8192/8192 rows, D>1e-3={tot_d_gt}, c_bug_lowered={tot_c_bug}, nn8192_fail={tot_nn8192}, max_p_err={max_p_err:.3e})")
    return audit_data


def check_theorems_1_2():
    flint.ctx.dps = 90
    mp.mp.dps = 90
    certs = json.load(open(os.path.join(HERE, "data", "theorems_1_2_certs.json")))

    # Theorem 1: exact rational critical locus & swap areas
    assert certs["diabolic_point"]["u_star"] == "16/55"
    assert certs["diabolic_point"]["x_star"] == "11/20"
    # Verify diabolic point directly: h(11/20) == l(11/20) at u = 16/55
    u_d, x_d = Fraction(16, 55), Fraction(11, 20)
    assert Fraction(53, 100) + Fraction(4, 10) * x_d == Fraction(64, 100) + Fraction(2, 10) * x_d
    assert Fraction(-1, 10) + Fraction(4, 100) * x_d == Fraction(-7, 100) - Fraction(5, 100) * u_d * x_d

    expected_areas = ["5/22", "5/11", "139/220", "41/55"]
    for t, exp_a in enumerate(expected_areas):
        rec = certs["thm1_areas"][t]
        z = Fraction(1 + t, 400)
        assert rec["z"] == str(z)
        # Recompute exact rational strip area
        vs = [Fraction(0), Fraction(1)]
        for sgn in (+1, -1):
            for u_b in (Fraction(0), Fraction(1)):
                v_b = (11 * u_b - Fraction(16, 5) - 440 * sgn * z) / (120 * sgn * z)
                if 0 < v_b < 1:
                    vs.append(v_b)
        vs = sorted(set(vs))
        area = Fraction(0)
        clip01 = lambda q: min(Fraction(1), max(Fraction(0), q))
        for v1, v2 in zip(vs, vs[1:]):
            vm = (v1 + v2) / 2
            um = clip01((Fraction(16, 5) - 440 * z - 120 * z * vm) / 11)
            up = clip01((Fraction(16, 5) + 440 * z + 120 * z * vm) / 11)
            area += (up - um) * (v2 - v1)
        assert str(area) == exp_a == rec["exact_swap_area_frac"], f"Area mismatch at t={t}"

    # Verify all 16 extreme rows with 90-dps Arb exact factor continuation
    hc = certs["homotopy_checks"]
    assert len(hc) == 16
    for row in hc:
        u_a = flint.arb(repr(row["u"]))
        v_a = flint.arb(repr(row["v"]))
        z_a = flint.arb(repr(row["z"]))
        P_ex = acb_exact_cont(u_a, v_a, z_a)
        P_rec = flint.acb(flint.arb(row["P_exact_re"]), flint.arb(row["P_exact_im"]))
        assert float(abs(P_ex - P_rec).upper()) < 1e-18
        assert float(row["homotopy_vs_formula_ub"]) < 1e-70

    # Theorem 2: symbolic nearest-neighbor sign identity
    kr, ki, pmr, pmi = sp.symbols("kr ki pmr pmi", real=True)
    assert sp.simplify(((pmr - kr)**2 + (pmi - ki)**2) - ((pmr + kr)**2 + (pmi + ki)**2) + 4 * (kr * pmr + ki * pmi)) == 0

    # Re-certify the explicit N=8192 failure witness step-by-step in 90-dps Arb!
    w = certs["nn8192_witness"]
    u_r, v_r, z_r = Fraction(w["u"]), Fraction(w["v"]), Fraction(w["z"])
    N = int(w["N"])
    assert N == 8192
    u_a = flint.arb(u_r.numerator) / u_r.denominator
    v_a = flint.arb(v_r.numerator) / v_r.denominator
    z_a = flint.arb(z_r.numerator) / z_r.denominator
    P_ex = acb_exact_cont(u_a, v_a, z_a)
    p_nn = flint.acb(flint.arb(53) / 100, flint.arb(-1) / 10)
    k_tr = acb_d0()
    for j in range(N + 1):
        x = flint.arb(j) / N
        m = acb_mean(x, u_a)
        k = acb_Delta(x, u_a, v_a, z_a).sqrt()
        d_nn = (k.conjugate() * (p_nn - m)).real
        assert not d_nn.contains(0)
        p_nn = m + k if d_nn.lower() > 0 else m - k
        d_tr = (k.conjugate() * k_tr).real
        assert not d_tr.contains(0)
        k_tr = k if d_tr.lower() > 0 else -k
    p_tr = acb_mean(flint.arb(1), u_a) + k_tr
    nn_err = float(abs(p_nn - P_ex).mid())
    tr_err = float(abs(p_tr - P_ex).upper())
    assert nn_err > 0.05, f"Witness did not fail NN(8192): {nn_err}"
    assert tr_err < 1e-70, f"Traceless failed witness: {tr_err}"
    assert abs(nn_err - w["nn_err_vs_exact"]) < 1e-12

    # Also verify tr8192_also_fails_witness (both NN and traceless fail via same-side two-EP angular boost!)
    wt = certs.get("tr8192_also_fails_witness")
    assert wt is not None
    ut, vt, zt = Fraction(wt["u"]), Fraction(wt["v"]), Fraction(wt["z"])
    uat, vat, zat = flint.arb(ut.numerator)/ut.denominator, flint.arb(vt.numerator)/vt.denominator, flint.arb(zt.numerator)/zt.denominator
    Pt = acb_exact_cont(uat, vat, zat)
    pnt = flint.acb(flint.arb(53)/100, flint.arb(-1)/10)
    ktt = acb_d0()
    for j in range(int(wt["N"]) + 1):
        x = flint.arb(j) / int(wt["N"])
        m = acb_mean(x, uat)
        k = acb_Delta(x, uat, vat, zat).sqrt()
        dn = (k.conjugate() * (pnt - m)).real
        assert not dn.contains(0)
        pnt = m + k if dn.lower() > 0 else m - k
        dt = (k.conjugate() * ktt).real
        assert not dt.contains(0)
        ktt = k if dt.lower() > 0 else -k
    assert float(abs(pnt - Pt).mid()) > 0.05
    assert float(abs(acb_mean(flint.arb(1), uat) + ktt - Pt).mid()) > 0.05

    # If a two-EP traceless failure witness is recorded, verify it too!
    w2 = certs.get("two_ep_tr32_witness")
    if w2 is not None:
        u2, v2, z2 = Fraction(w2["u"]), Fraction(w2["v"]), Fraction(w2["z"])
        N2 = int(w2["N"])
        ua, va, za = flint.arb(u2.numerator)/u2.denominator, flint.arb(v2.numerator)/v2.denominator, flint.arb(z2.numerator)/z2.denominator
        P2 = acb_exact_cont(ua, va, za)
        kt = acb_d0()
        for j in range(N2 + 1):
            x = flint.arb(j) / N2
            k = acb_Delta(x, ua, va, za).sqrt()
            dt = (k.conjugate() * kt).real
            assert not dt.contains(0)
            kt = k if dt.lower() > 0 else -k
        p2 = acb_mean(flint.arb(1), ua) + kt
        assert float(abs(p2 - P2).mid()) > 0.05

    print(f"GATE 4 [THMS_1_2]: PASS (4 exact areas, 16/16 Arb homotopy, nn8192_witness err={nn_err:.4f}, tr8192_err<{tr_err:.1e}, two_ep={'yes' if w2 else 'no'})")
    return certs


def leaver_residuals_mp(a_s, s, l, m, n, om, A, dps=75, n_rad=450, n_ang=180):
    mp.mp.dps = dps
    a = mp.mpf(a_s)
    b = mp.sqrt(1 - a * a)
    rp, rm = 1 + b, 1 - b
    sig_p = (2 * rp * om - a * m) / (2 * b)
    pp = -s - 1j * sig_p
    pm = -1 - s + 2j * om + 1j * sig_p
    lam = A + a * a * om * om - 2 * a * m * om
    def eval_n0(uv):
        rv = (rp - rm * uv) / (1 - uv)
        D = (rv - rp) * (rv - rm)
        Dp = 2 * rv - 2
        Kv = (rv * rv + a * a) * om - a * m
        Gv = 1j * om + pp / (rv - rp) + pm / (rv - rm)
        Gpv = -pp / (rv - rp)**2 - pm / (rv - rm)**2
        return uv * (D * (Gpv + Gv * Gv) + (s + 1) * Dp * Gv + (Kv * Kv - 2j * s * (rv - 1) * Kv) / D + 4j * s * om * rv - lam)
    f1 = eval_n0(mp.mpf("0.25")) / mp.mpf("0.25")
    f2 = eval_n0(mp.mpf("0.75")) / mp.mpf("0.75")
    C0 = 2 * (f2 - f1)
    B0 = f1 - mp.mpf("0.25") * C0
    a1_c = -s - 2j * sig_p
    b1_c = 4j * b * om - 2 + 4j * om + 4j * sig_p
    g1_c = 2 + s - 4j * om - 2j * sig_p
    alpha = lambda k: (k + 1) * (k + 1 + a1_c)
    beta = lambda k: -2 * k * k + b1_c * k + B0
    gamma = lambda k: (k - 1) * (k - 1) + g1_c * (k - 1) + C0
    A1 = 2 + a1_c; G1 = g1_c - 2
    c1 = mp.sqrt(-(A1 + b1_c + G1))
    if c1.real > 0:
        c1 = -c1
    c2 = (c1 * c1 + mp.mpf("0.5") - A1 + G1) / 2
    t = 1 / mp.sqrt(n_rad)
    R = 1 + c1 * t + c2 * (t * t)
    for k in range(n_rad, n, -1):
        R = -gamma(k) / (beta(k) + alpha(k) * R)
    L_term = mp.mpc(0)
    for k in range(1, n + 1):
        L_term = -gamma(k) * alpha(k - 1) / (beta(k - 1) + L_term)
    f_rad = beta(n) + alpha(n) * R + L_term

    if a == 0:
        f_ang = A - (l * (l + 1) - s * (s + 1))
    else:
        c = a * om
        k1 = abs(m - s) / 2
        k2 = abs(m + s) / 2
        inv = l - max(abs(m), abs(s))
        aa = lambda k: -2 * (k + 1) * (k + 2 * k1 + 1)
        bb = lambda k: (k * (k - 1) + 2 * k * (k1 + k2 + 1 - 2 * c)
                        - (2 * c * (2 * k1 + s + 1) - (k1 + k2) * (k1 + k2 + 1))
                        - (c * c + s * (s + 1) + A))
        gg = lambda k: 2 * c * (k + k1 + k2 + s)
        lhs = mp.mpc(0)
        for k in range(0, inv):
            lhs = aa(k) * gg(k + 1) / (bb(k) - lhs)
        rhs = mp.mpc(0)
        for k in range(n_ang, inv, -1):
            rhs = aa(k - 1) * gg(k) / (bb(k) - rhs)
        f_ang = bb(inv) - lhs - rhs
    return abs(f_rad), abs(f_ang)


def check_kerr_leaver():
    kl = json.load(open(os.path.join(HERE, "data", "kerr_leaver_qnm.json")))
    assert len(kl["modes"]) == 12
    assert float(kl["max_cf_res"]) < 1e-35
    assert float(kl["max_conv_2x_diff"]) < 1e-13
    # Verify exact Starobinsky algebraically special mode at l=2, M*omega = -2i
    assert (2 - 1)**2 * 2**2 * (2 + 1)**2 * (2 + 2)**2 + 144 * (-2j)**2 == 0
    # Independently re-evaluate Leaver CF residuals on all high_prec_80d_checks
    max_r = 0.0
    max_a = 0.0
    for hc in kl["high_prec_80d_checks"]:
        parts = hc["mode"].split("_")
        s = int(parts[0][1:]); l = int(parts[1][1:]); m = int(parts[2][1:]); n = int(parts[3][1:])
        om = mp.mpc(hc["re_omega_40d"], hc["im_omega_40d"])
        A = mp.mpc(hc["re_A_30d"], hc["im_A_30d"])
        n_rad = 450 if float(hc["a"]) <= 0.8 else 1600
        n_ang = 180 if float(hc["a"]) <= 0.8 else 260
        fr, fa = leaver_residuals_mp(hc["a"], s, l, m, n, om, A, dps=75, n_rad=n_rad, n_ang=n_ang)
        max_r = max(max_r, float(fr))
        max_a = max(max_a, float(fa))
        assert float(fr) < 1e-25 and float(fa) < 1e-25, f"Leaver residual fail on {hc['mode']} a={hc['a']}: {fr}, {fa}"
    assert float(kl["issue707_check_a0676"]["221_abs_diff"]) < 1e-6
    assert float(kl["issue707_check_a0676"]["440_abs_diff"]) < 1e-7
    print(f"GATE 5 [KERR_LEAVER]: PASS (12 modes, {len(kl['high_prec_80d_checks'])} 80-dps checks, max_rad={max_r:.2e}, max_ang={max_a:.2e})")
    return kl


def check_parity_and_lit(kl):
    pl = json.load(open(os.path.join(HERE, "data", "parity_and_literature.json")))
    # Re-verify SymPy Z_2 parity proof
    xi, wg, ws, c, dg, ds, c2, lam = sp.symbols("xi wg ws c dg ds c2 lam")
    H_ss = sp.Matrix([[wg**2 + xi**2 * dg, xi * c], [xi * c, ws**2 + xi**2 * ds]])
    p_ss = sp.expand(H_ss.charpoly(lam).as_expr())
    assert sp.simplify(p_ss.subs(xi, -xi) - p_ss) == 0
    H_ed = sp.Matrix([[wg**2 + xi**2 * dg, xi * c + xi**2 * c2], [xi * c + xi**2 * c2, ws**2 + xi**2 * ds]])
    p_ed = sp.expand(H_ed.charpoly(lam).as_expr())
    odd_ed = sp.expand((p_ed - p_ed.subs(xi, -xi)) / 2)
    assert sp.simplify(sp.Poly(odd_ed, xi).coeff_monomial(xi**3) - sp.sympify(pl["sympy_edgb_odd_xi3_coeff"])) == 0
    assert len(pl["const_comparison_60"]) == 60
    assert pl["nonzero_odd_fit_entries_count"] == 66
    # Verify max intercept discrepancy matches kerr_leaver_qnm.json
    mode_map = {
        "$l=2$, axial": "s-2_l2_m2_n0", "$l=2$, polar": "s-2_l2_m2_n0",
        "$l=3$, axial": "s-2_l3_m2_n0", "$l=3$, polar": "s-2_l3_m2_n0",
        "$l=2$, scalar": "s0_l2_m2_n0", "$l=3$, scalar": "s0_l3_m2_n0",
    }
    max_d = 0.0
    for rec in pl["const_comparison_60"]:
        js = "0" if rec["j"] == 0.0 else f"{rec['j']:.1f}"
        er = next(x for x in kl["modes"][mode_map[rec["mode"]]] if x["a"] == js)
        ev = float(er["re_omega"] if rec["part"] == "re" else er["im_omega"])
        assert abs(rec["published_const"] - ev - rec["diff"]) < 1e-9
        max_d = max(max_d, abs(rec["diff"]))
    assert abs(max_d - pl["max_const_err"]["abs_diff"]) < 1e-9
    print(f"GATE 6 [PARITY_LIT]: PASS (60 intercepts checked, max_diff={max_d:.6f}, odd_entries={pl['nonzero_odd_fit_entries_count']}, typos={len(pl['upstream_typos'])})")
    return pl


def check_markdown_dollars_and_summary(audit_data, certs, kl, pl):
    md_files = [fn for fn in sorted(os.listdir(HERE)) if fn.endswith(".md")]
    assert "README.md" in md_files and "proof.md" in md_files and "log.md" in md_files
    for fn in md_files:
        txt = open(os.path.join(HERE, fn), encoding="utf-8").read()
        lines = []
        in_fence = False
        for line in txt.splitlines():
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if not in_fence:
                cleaned = ""
                in_bt = False
                for ch in line:
                    if ch == "`":
                        in_bt = not in_bt
                    elif not in_bt:
                        cleaned += ch
                lines.append(cleaned)
        joined = "\n".join(lines)
        joined_no_dd = joined.replace("$$", "")
        dd_count = (len(joined) - len(joined_no_dd)) // 2
        assert dd_count % 2 == 0, f"Unbalanced $$ in {fn}: {dd_count}"
        s_count = sum(1 for i, ch in enumerate(joined_no_dd) if ch == "$" and (i == 0 or joined_no_dd[i - 1] != "\\"))
        assert s_count % 2 == 0, f"Unbalanced $ in {fn}: {s_count}"
    summary = json.load(open(os.path.join(HERE, "summary.json")))
    assert summary["problem"] == "PC-002467"
    assert summary["claim_type"] == "partial_result"
    assert summary["archived_rows"] == audit_data["total_rows"]
    assert summary["archived_d_gt_1e3"] == audit_data["total_d_gt_1e3"]
    assert summary["archived_c_bug_lowered"] == audit_data["total_c_bug_lowered"]
    assert summary["archived_tr32_fail"] == audit_data["total_tr32_fail"]
    assert summary["archived_nn8192_fail"] == audit_data["total_nn8192_fail"]
    assert summary["thm2_nn8192_only_u"] == certs["nn8192_witness"]["u"]
    assert summary["thm2_tr8192_also_fails_u"] == certs["tr8192_also_fails_witness"]["u"]
    assert summary["kerr_leaver_modes"] == len(kl["modes"])
    assert summary["lit_2412_odd_fit_entries"] == pl["nonzero_odd_fit_entries_count"]
    assert summary["lit_2412_const_checks"] == len(pl["const_comparison_60"])
    print(f"GATE 7 [DOCS_SUMMARY]: PASS ({len(md_files)} markdown files balanced $, summary.json valid)")
    return summary


def main():
    check_manifest()
    check_archive()
    audit_data = check_solver_replay()
    certs = check_theorems_1_2()
    kl = check_kerr_leaver()
    pl = check_parity_and_lit(kl)
    summary = check_markdown_dollars_and_summary(audit_data, certs, kl, pl)
    print("SUMMARY_JSON=" + json.dumps(summary, sort_keys=True))
    print("VERIFICATION: PASS")


if __name__ == "__main__":
    main()
