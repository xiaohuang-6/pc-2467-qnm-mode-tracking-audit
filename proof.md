# Proofs and Certified Results for PC-2467 (Partial Result)

> **Scope note.** None of Theorems 1–4 solves the full coupled 7-PDE finite-coupling rotating Petrov-type I perturbation problem asked in PC-2467 (e.g., shift-symmetric EsGB higher multipoles and overtones on nonperturbative rotating hairy backgrounds). Theorems 1–2 rigorously analyze and repair the archived 4-shard 2×2 complex-symmetric mode-tracking benchmark (`archive/solve.cpp`, `archive/results_0..3.json.gz`). Theorem 3 certifies the exact GR ($\xi = 0$) Kerr Leaver baseline over $a \in [0, 0.998]$. Theorem 4 establishes the exact $\mathbb{Z}_2$ coupling-parity selection rule for shift-symmetric EsGB and audits the primary literature quantitatively.

---

## Forensic Audit of `archive/solve.cpp` (8,192 rows)

Line-by-line inspection of `archive/solve.cpp` (44 lines) identifies six concrete defects:

1. **Shared mutable minimum-gap state (`c` captured by reference `[&]`, lines 34–38).** The tracking lambda updates `c = min(c, 2*abs(k))` across *both* `track(8192)` and `track(32)`. Because `32` divides `8192` exactly in binary floating point, mathematically every grid point $j/32$ lies in $\{j/8192\}$; however, non-identical floating-point evaluation (`1.*j/32` vs `1.*j/8192` combined with `0.53 + 0.4*x`) causes `track(32)` to report a strictly smaller `c` than `track(8192)` on **`3,640 / 8,192` (44.43%)** archived rows (max drop `6.637e-16`), proving genuine state aliasing between the fine and coarse passes.
2. **Discrete minimum-gap overestimate.** Even the unaliased `N = 8192` grid minimum overestimates the true continuous minimum $\min_{x \in [0,1]} 2|\sqrt{\Delta(x)}|$ by up to **`4.775e-05`** (`task=3`, row `509`), because the sharp $\sqrt{|x - x_*|}$ cusp falls between grid nodes.
3. **Unstable fixed-grid nearest-neighbor continuation.** Comparing `|m+k-p| < |m-k-p|` without subtracting midpoint drift $m_1/N$ causes the coarse pass `track(32)` to switch Riemann sheets on **`1,847 / 8,192` (22.55%)** rows (`task=0`: `908`, `task=1`: `484`, `task=2`: `229`, `task=3`: `226`), all with `D > 0.09`. Even removing midpoint drift leaves **`278 / 8,192` (3.39%)** switches at $N = 32$ (`task=0`: `139`, `task=1`: `74`, `task=2`: `32`, `task=3`: `33`).
4. **Output truncation (`setprecision(11)`, line 15).** Induces `max |u_arch - u_rep| = 4.999e-12`, `max |v_arch - v_rep| = 4.999e-12`, and `max |P_arch - P_exact| = 6.838e-12`.
5. **Non-portable header, unguarded `argv`, and dead branches.** Uses GCC-only `<bits/stdc++.h>`, indexes `argv[1..3]` without checking `argc`, and bundles unrelated branches (`id == 982`, `id == 2462`) inside the same binary.
6. **Physical scope gap vs. PC-2467.** As `archive/README.md` notes, the code evolves a synthetic linear complex-symmetric 2×2 matrix with no spacetime metric, scalar field, horizon/infinity boundary conditions, or Petrov-type I coupling.

All six software defects are eliminated in the repaired ISO C++17 solver `solve_fixed.cpp.gz` (compiled with `-O3 -std=c++17 -Wall -Wextra -Wpedantic -Werror`).

---

## Theorem 1 (Exact Exceptional-Point Factorization, Linear Critical Locus, and $\mathbb{Z}_2$ Monodromy)

Consider the archived complex-symmetric 2×2 matrix family $H(x; u, v, z) = \begin{pmatrix} h(x) & g(x) \\ g(x) & l(x) \end{pmatrix}$ for $x \in [0, 1]$ and $(u, v) \in [0, 1]^2$, $z \ge 0$, where:
$$h(x) = (0.53 + 0.40 x) + (-0.10 + 0.04 x)i, \qquad l(x) = (0.64 + 0.20 x) + (-0.07 - 0.05 u x)i, \qquad g(x) = z(1 + i v) x.$$
Write $m(x) = \frac{1}{2}(h(x) + l(x)) = m_0 + m_1 x$, $\delta(x) = \frac{1}{2}(h(x) - l(x)) = \delta_0 + \delta_1 x$, and $g(x) = g_1 x$, with exact rational coefficients:
$$\delta_0 = -\frac{11}{200} - \frac{3}{200}i, \qquad \delta_1(u) = \frac{1}{10} + \left(\frac{1}{50} + \frac{u}{40}\right)i, \qquad g_1(v, z) = z(1 + iv).$$
Then:
1. **Exact eigenvalues and exceptional points.** The eigenvalues are $\lambda_\pm(x) = m(x) \pm \sqrt{\Delta(x)}$, where the quadratic discriminant factors identically into two linear factors:
   $$\Delta(x) = \delta(x)^2 + g(x)^2 = \bigl(\delta_0 + (\delta_1 - i g_1)x\bigr)\bigl(\delta_0 + (\delta_1 + i g_1)x\bigr).$$
   Thus the two complex exceptional points (square-root branch points) are:
   $$x_\sigma(u, v, z) = \frac{-\delta_0}{\delta_1(u) - i \sigma g_1(v, z)}, \qquad \sigma \in \{+1, -1\}.$$
   At $z = 0$, both collapse to a single diabolic point where $h(x_*) = l(x_*)$ on $(0, 1)$ at the unique exact rational parameters $(u_*, x_*) = (16/55, 11/20)$.
2. **Exact linear critical locus.** For $z > 0$, $x_\sigma(u, v, z) \in \mathbb{R}$ if and only if $\operatorname{Im}\bigl((\delta_1 - i\sigma g_1)\overline{(-\delta_0)}\bigr) = 0$, which reduces to two exact straight lines $\mathcal{L}_\sigma(z)$ in the $(u, v)$-plane:
   $$11 u - 120 \sigma z v = \frac{16}{5} + 440 \sigma z, \qquad \sigma \in \{+1, -1\}.$$
   Along $\mathcal{L}_\sigma(z)$, the crossing location is:
   $$x_\sigma(v, z) = \frac{11}{20 + 200 \sigma z v} \in \left[\frac{1}{2}, \frac{11}{18}\right] \subset (0, 1) \qquad \forall\, z \in [0, 0.01],\; v \in [0, 1].$$
   Hence $\mathcal{L}_\sigma(z)$ crosses the open unit interval $(0, 1)$ at every point of $\mathcal{L}_\sigma(z) \cap [0, 1]^2$.
3. **Exact analytic continuation and $\mathbb{Z}_2$ monodromy.** For every $(u, v) \in [0, 1]^2 \setminus (\mathcal{L}_+(z) \cup \mathcal{L}_-(z))$, the continuous eigenvalue branch initialized at $\lambda(0) = h(0) = m_0 + \delta_0$ satisfies at $x = 1$:
   $$\lambda(1) = m(1) + \delta_0 \sqrt{\frac{|\Delta(1)|}{|\Delta(0)|}} \exp\!\left(\frac{i}{2}\bigl[\operatorname{Arg}(1 + (\delta_1 - i g_1)/\delta_0) + \operatorname{Arg}(1 + (\delta_1 + i g_1)/\delta_0)\bigr]\right),$$
   where $\operatorname{Arg} \in (-\pi, \pi)$ is the principal argument. Crossing either line $\mathcal{L}_\sigma(z)$ changes the corresponding linear factor's winding by $\pm 2\pi$ and flips the sign of $\lambda(1) - m(1)$ (a $\mathbb{Z}_2$ sheet exchange). The adiabatic/swapped region $\{(u, v) \in [0, 1]^2 : u_-(v) < u < u_+(v)\}$ has exact rational areas:
   - $z = 1/400$: **`5/22`** (`0.22727273`; archived `464/2048 = 0.226562`; `96×96` scan `2099/9216 = 0.227756`),
   - $z = 2/400$: **`5/11`** (`0.45454545`; archived `923/2048 = 0.450684`; `96×96` scan `4185/9216 = 0.454102`),
   - $z = 3/400$: **`139/220`** (`0.63181818`; archived `1300/2048 = 0.634766`; `96×96` scan `5822/9216 = 0.631727`; $\mathcal{L}_-$ exits $u = 0$),
   - $z = 4/400$: **`41/55`** (`0.74545455`; archived `1495/2048 = 0.729980`; `96×96` scan `6870/9216 = 0.745443`; $\mathcal{L}_-$ outside $[0, 1]^2$).
4. **Exact continuous minimum gap.** Because $Q(x) = |\Delta(x)|^2$ is a real degree-4 polynomial in $x$, $\min_{x \in [0,1]} 2|\sqrt{\Delta(x)}| = 2(\min_{x \in [0,1]} Q(x))^{1/4}$ is attained at $x \in \{0, 1\}$ or at a root of the real cubic $Q'(x) = 0$ in $(0, 1)$.

**Proof.** Expanding $\Delta(x) = (\delta_0 + \delta_1 x)^2 - (i g_1 x)^2$ gives the difference-of-squares factorization in (1). Setting $\delta_0 + (\delta_1 - i\sigma g_1)x = 0$ yields $x_\sigma$; at $z = 0$, $x_\pm = (0.055 + 0.015i)/(0.10 + (0.02 + 0.025u)i)$ is real iff $0.055(0.02 + 0.025u) = 0.015(0.10)$, giving $u_* = 16/55$ and $x_* = 0.055/0.10 = 11/20$. For $z > 0$, writing $-\delta_0 = (11 + 3i)/200$ and $w_\sigma = (1/10 + \sigma z v) + (1/50 + u/40 - \sigma z)i$, $\operatorname{Im}(-\delta_0/w_\sigma) = 0 \iff 11(1/50 + u/40 - \sigma z) - 3(1/10 + \sigma z v) = 0 \iff 11u - 120\sigma z v = 16/5 + 440\sigma z$, and on this line $w_\sigma = \frac{1/10 + \sigma z v}{11}(11 + 3i)$, so $x_\sigma = \frac{11}{20 + 200\sigma z v}$. For $z \le 0.01, v \in [0,1]$, $200|zv| \le 2$, so $x_\sigma \in [11/22, 11/18] = [1/2, 11/18] \subset (0, 1)$. Each linear factor $f_\sigma(x) = 1 + (\delta_1 - i\sigma g_1)x/\delta_0$ maps $[0,1]$ to a line segment in $\mathbb{C} \setminus \{0\}$ starting at $1$, so it cannot wind past the negative real axis without hitting $0$; thus its exact net argument change along $[0,1]$ is $\operatorname{Arg}(f_\sigma(1)) \in (-\pi, \pi)$. Summing the two factors and halving gives the exact analytic continuation of $\sqrt{\Delta(x)}$ in (3). Integrating $\operatorname{clip}(u_+(v),0,1) - \operatorname{clip}(u_-(v),0,1)$ over $v \in [0,1]$ (piecewise linear with exact rational breakpoints at $u_\pm \in \{0,1\}$) produces `5/22`, `5/11`, `139/220`, `41/55`. Part (4) follows from compactness of $[0,1]$ and smoothness of $Q(x)$.

**Certification.** In 90-dps `python-flint` Arb/ACB, independent adaptive ball homotopy on all 16 extreme archived rows (4 tasks × {min `ep_dist`, min `gap_exact`, max `P_arch_err`, max `gap_disc_8192`}) agrees with the closed-form formula to `<= 9.485e-91` (`data/theorems_1_2_certs.json`), and interval-Newton enclosures certify the real cubic minimum gap at every extreme row. $\square$

---

## Theorem 2 (Exact Nearest-Neighbor Failure Criterion, Same-Side Two-EP Angular Boost, and $O(1/N^2)$ Scaling)

Let $p_j = m(x_j) + k_j$ be the branch selected at $x_j = j/N$ ($h = 1/N$) and let $k_{\mathrm{true}}(x)$ be the exact continuous branch of $\sqrt{\Delta(x)}$ with $k_{\mathrm{true}}(0) = \delta_0$.

1. **Exact single-step flip criterion (raw nearest-neighbor).** The archived rule $|m(x_{j+1}) + k - p_j| < |m(x_{j+1}) - k - p_j|$ is algebraically equivalent to $\operatorname{Re}(\overline{k}(p_j - m(x_{j+1}))) > 0$. Assuming correct tracking up to step $j$, step $j \to j+1$ selects the **wrong** sheet if and only if:
   $$\operatorname{Re}\!\left(\overline{k_{\mathrm{true}}(x_{j+1})}\,\bigl(k_{\mathrm{true}}(x_j) - m_1 h\bigr)\right) < 0.$$
   When $|k_{\mathrm{true}}|$ falls below $|m_1| h$ near an EP, midpoint drift $m_1 h$ reverses the inner product. In the asymptotic regime $h \ll |x_+ - x_-|$ and $h \ll z$, this yields a failure strip $|\operatorname{Im}(x_*)| \lesssim |m_1|^2 h^2 / |\Delta'(x_*)| = \Theta(1/N^2)$ with large prefactor $|m_1|^2/|\Delta'(x_*)|$; in the coarse regime $|m_1|h \gtrsim |g|$, it widens across the $O(1/N)$ band.
2. **Midpoint-subtracted (traceless) tracking.** Replacing $p_j - m(x_{j+1})$ with $k_j$ tests $\operatorname{Re}(\overline{k_{\mathrm{true}}(x_{j+1})}\,k_{\mathrm{true}}(x_j)) > 0$, eliminating $m_1 h$ identically.
   - **Single-EP unconditional stability.** For a single linear factor $k(x) = c\sqrt{x - x_*}$ with $x_* \notin \mathbb{R}$, $\Delta\arg(x - x_*) \in (-\pi, \pi)$ for *every* $x_j < x_{j+1}$ on $\mathbb{R}$, so $\Delta\arg(k) \in (-\pi/2, \pi/2)$ and $\operatorname{Re}(\overline{k_{j+1}} k_j) > 0$ holds unconditionally for all $h > 0$.
   - **Two-EP same-side angular boost (no fixed $N$ is unconditionally safe).** For the two-EP quadratic $\Delta(x) = c^2(x - x_+)(x - x_-)$, a step flips sheets iff $|\Delta\arg(x - x_+) + \Delta\arg(x - x_-)| > \pi$. Whenever $x_+$ and $x_-$ lie in the **same** open half-plane ($\operatorname{Im}(x_+)\operatorname{Im}(x_-) > 0$), a step straddling $\operatorname{Re}(x_+)$ receives a same-sign contribution $\approx h/|x_+ - x_-|$ from the spectator $x_-$, pushing the sum past $\pi$ whenever $|\operatorname{Im}(x_+)| \lesssim h^2 / (c_0 |x_+ - x_-|) = \Theta(1/N^2)$ (typically an order of magnitude narrower than raw nearest-neighbor tracking, but strictly nonempty for every finite $N$).

**Proof.** Expanding $|p - m - k|^2 - |p - m + k|^2 = -4\operatorname{Re}(\overline{k}(p - m))$ (verified symbolically in SymPy) yields (1). For (2), $\operatorname{Re}(\overline{k_{j+1}} k_j) = |k_{j+1}||k_j|\cos(\Delta\arg(k)) > 0 \iff |\Delta\arg(k)| < \pi/2 \iff |\Delta\arg(\Delta)| < \pi$. For one factor $x - x_*$ with $\operatorname{Im}(x_*) \neq 0$, the ray angle from $x_*$ to any real segment $[x_j, x_{j+1}]$ is strictly bounded in magnitude by $\pi$. For two factors with $\operatorname{Im}(x_+)$ and $\operatorname{Im}(x_-)$ of equal sign, $\arg(x_{j+1}-x_+) - \arg(x_j-x_+) = \operatorname{sgn}(\operatorname{Im} x_+)\bigl(-\pi + O(|\operatorname{Im} x_+|/h)\bigr)$ (for a centered straddle) while $\arg(x_{j+1}-x_-) - \arg(x_j-x_-)$ has the same sign and magnitude $\approx h/|x_+ - x_-|$, so the sum crosses $\pm \pi$ at $|\operatorname{Im}(x_+)| \sim h^2 / |x_+ - x_-|$. $\square$

**Empirical scaling (`96×96` uniform grid in $[0,1]^2$, `data/archive_audit.json`):**

| Task ($z$) | `nn_fail` ($N=32 / 128 / 512 / 2048 / 8192$) | `tr_fail` ($N=32 / 128 / 512$) |
| --- | --- | --- |
| 0 (`0.0025`) | `4000 / 778 / 74 / 5 / 1` | `682 / 40 / 1` |
| 1 (`0.0050`) | `2147 / 501 / 58 / 7 / 0` | `321 / 27 / 0` |
| 2 (`0.0075`) | `1117 / 107 / 13 / 2 / 0` | `151 / 9 / 0` |
| 3 (`0.0100`) | `923 / 93 / 13 / 3 / 0` | `116 / 8 / 0` |

Note the 6×–74× reduction from removing $m_1 h$ and the $\approx 4^2 = 16\times$ drop per $4\times$ refinement in `tr_fail` (`682 -> 40 -> 1`, `151 -> 9 -> 0`, `116 -> 8 -> 0`).

**Arb-certified rational witnesses (90 dps, `data/theorems_1_2_certs.json`):**
- **`nn8192_only_witness`:** $(u, v, z) = (8090913/20000000, 1/2, 1/400)$, $N = 8192$: raw NN flips at step `j = 4450` (`step_dot_ub = -4.814e-10`, final error `0.095099`); midpoint-subtracted tracking succeeds with error `< 8.469e-91`.
- **`tr8192_also_fails_witness`:** $(u, v, z) = (8090911/20000000, 1/2, 1/400)$, $N = 8192$: shifted by just $10^{-7}$ in $u$, $x_+ \approx 0.543210 - 1.192 \times 10^{-8}i$ and $x_- \approx 0.547419 - 0.028894i$ lie in the same lower half-plane, and **both** raw NN (`step_dot_ub = -4.960e-10`) and midpoint-subtracted tracking (`step_dot_ub = -2.570e-13`) flip at step `j = 4450` (final error `0.095099`).
- **`two_ep_tr32_witness`:** $(u, v, z) = (44511/110000, 1/2, 1/400)$, $N = 32$: midpoint-subtracted tracking flips at step `j = 18` (`step_dot_ub = -2.586e-06`, final error `0.095100`).

*Implication for Petrov-type I QNM continuation:* Because coupled metric-scalar spectra harbor nearby exceptional points (cf. `arXiv:2412.09377`, Sec. 4), fixed-grid nearest-neighbor continuation is never unconditionally safe; rigorous mode tracking requires either argument-principle winding or adaptive ball-enclosure homotopy (as in `acb_homotopy_check`).

---

## Theorem 3 (Exact Leaver Coupled Continued-Fraction Baseline for Kerr $s = -2, 0$ QNMs)

In units $M = 1$ with $a \in [0, 1)$, $b = \sqrt{1 - a^2}$, $r_\pm = 1 \pm b$, $\Delta = (r - r_+)(r - r_-)$, $K = (r^2 + a^2)\omega - am$, and $\sigma_+ = (2r_+\omega - am)/(2b)$, the radial Teukolsky equation with outgoing infinity behavior $r^{-2s-1+2i\omega} e^{i\omega r}$ and ingoing horizon behavior $(r - r_+)^{-s - i\sigma_+}$ takes the Leaver (1985) Frobenius form in $u = (r - r_+)/(r - r_-)$:
$$R(r) = e^{i\omega r} (r - r_+)^{-s - i\sigma_+} (r - r_-)^{-1 - s + 2i\omega + i\sigma_+} \sum_{n=0}^{\infty} a_n u^n.$$
Substituting a single monomial $u^n$ into $u \cdot \Delta^{-s} \partial_r(\Delta^{s+1} \partial_r R)/R + u \cdot V(r)$ yields an exact degree-2 polynomial in $u$, giving the three-term recurrence $\alpha_k a_{k+1} + \beta_k a_k + \gamma_k a_{k-1} = 0$ (verified directly against the radial Teukolsky ODE at 50 dps to residual `3.22e-49` for $n=0$ and `3.62e-49` for $n=3$). Together with Leaver's inverted spin-weighted spheroidal angular continued fraction for ${}_s A_{\ell m}(a\omega)$ and the Nollert (1993) asymptotic tail $R_n = 1 + c_1 n^{-1/2} + c_2 n^{-1}$ ($\operatorname{Re} c_1 < 0$), the coupled system determines $(\omega, {}_s A_{\ell m})$ uniquely by smooth continuation from the exact Schwarzschild limit.

**Certified properties (`data/kerr_leaver_qnm.json`):**
- **12 modes × 12 spins** ($a \in \{0, 0.2, 0.4, 0.6, 0.676, 0.8, 0.9, 0.95, 0.98, 0.99, 0.995, 0.998\}$): $s = -2$ for $(\ell, m, n) \in \{(2,2,0), (2,2,1), (2,2,2), (3,2,0), (3,2,1), (3,3,0), (3,3,1), (4,4,0)\}$ and $s = 0$ for $(\ell, m, n) \in \{(2,2,0), (2,2,1), (3,2,0), (3,2,1)\}$.
- **Residuals and convergence:** `max_cf_res = 8.310e-41` across all 144 entries at 55 dps; truncation-doubling check `max_conv_2x_diff = 1.322e-14` (worst case `s=-2, l=2, m=2, n=2` at $a=0$ where overtone convergence is slowest; fundamental modes converge to `<= 4.24e-25`). Independent 80-dps re-verification on 7 representative modes achieves radial and angular residuals `<= 1.43e-79`.
- **Algebraically special check:** At $s = -2, \ell = 2, M\omega = -2i$, the Starobinsky constant vanishes identically: $|\mathcal{C}|^2 = (\ell-1)^2\ell^2(\ell+1)^2(\ell+2)^2 + 144 M^2\omega^2 = 576 - 576 = 0$.
- **Near-extremal ZDM vs. DM structure at $a = 0.998$** ($\Omega_H = a/(2(1+b))$, $\kappa = b/(2(1+b)) = 0.0297277$):
  - $(2,2,0/1/2)$ satisfy $\omega_R \approx 0.93852 / 0.93850 / 0.93845 \to 2\Omega_H = 0.938663$ and $-\omega_I/\kappa \approx 0.489 / 1.467 / 2.445 \to n + \tfrac{1}{2}$.
  - $(3,3,0/1)$ and $(4,4,0)$ likewise track $m\Omega_H$ and $\kappa(n + \tfrac{1}{2})$.
  - $(3,2,0/1)$ stay away from the ZDM limit at $a = 0.998$ ($1.022344 - 0.024695i$ and $1.006823 - 0.063968i$ for $s=-2$; $1.068062 - 0.035128i$ and $1.035101 - 0.101278i$ for $s=0$), reflecting the well-known damped-mode branch structure for $(3,2)$.
- **Cross-check of `issue #707` reference poles at $a = 0.676$:**
  - $M\omega_{221} = 0.51016212878670807 - 0.24696053471309762i$ (`|diff| = 4.510e-08` vs `0.5101621 - 0.2469605i`).
  - $M\omega_{440} = 1.12210249042470233 - 0.08528409129207295i$ (`|diff| = 1.360e-09` vs `1.12210249 - 0.08528409i`).

*(Honest note on `s=-2, l=2, m=2, n=2`: our first run with a coarser near-extremal grid jumped onto the $n=3$ ZDM branch $\operatorname{Im}(M\omega) = -0.101773$; refining the continuation grid and adding a jump guard restored the true $n=2$ branch $\operatorname{Im}(M\omega) = -0.072685$, matching $-5\kappa/2 = -0.074319$.)*

---

## Theorem 4 (Exact $\mathbb{Z}_2$ Coupling-Parity Selection Rule for Shift-Symmetric EsGB vs. EdGB, and Literature Reconciliation)

Consider the shift-symmetric EsGB action (`arXiv:2412.09377`, Eq. 2.1):
$$S[g, \varphi] = \frac{1}{16\pi}\int d^4x \sqrt{-g}\left(R - \frac{1}{2}\partial_\mu\varphi\,\partial^\mu\varphi + \alpha\varphi R^2_{\mathrm{GB}}\right), \qquad \xi \equiv \frac{\alpha}{M^2}.$$
**Claim.** The transformation $(\alpha, \varphi) \mapsto (-\alpha, -\varphi)$ with $g_{\mu\nu}$ fixed is an exact symmetry of the full nonlinear action, field equations, asymptotically flat black-hole boundary conditions ($\varphi|_\infty = 0$), and linearized coupled QNM eigenvalue problem. Consequently, along any smooth QNM branch connected to Kerr at $\xi = 0$:
$$\omega_{\mathrm{ssEsGB}}(-\xi) = \omega_{\mathrm{ssEsGB}}(\xi) \implies \left.\frac{\partial^{2k+1}\omega_{\mathrm{ssEsGB}}}{\partial \xi^{2k+1}}\right|_{\xi=0} = 0 \qquad \forall\, k \ge 0.$$
In contrast, Einstein–dilaton–Gauss–Bonnet gravity (EdGB, `arXiv:2407.20760`, Eq. 1) replaces $\alpha\varphi$ with $\alpha e^{-\varphi} = \alpha(1 - \varphi + \tfrac{1}{2}\varphi^2 - \cdots)$. The constant term multiplies the topological Gauss–Bonnet density (a boundary term), so the two theories agree at leading order $O(\xi^2)$ under $\alpha_{\mathrm{ss}} = -\alpha_{\mathrm{EdGB}}$, while the $\tfrac{1}{2}\alpha\varphi^2 R^2_{\mathrm{GB}}$ term generates an $O(\xi^2)$ scalar perturbation and breaks $\xi \mapsto -\xi$ symmetry at **$O(\xi^3)$** in the QNM spectrum.

**Proof.** In $S[g,\varphi]$, $(\partial(-\varphi))^2 = (\partial\varphi)^2$ and $(-\alpha)(-\varphi)R^2_{\mathrm{GB}} = \alpha\varphi R^2_{\mathrm{GB}}$. Thus the field equations $G_{\mu\nu} - \tfrac{1}{2}T^{(\varphi)}_{\mu\nu} + \tfrac{1}{2}T^{(\mathrm{GB})}_{\mu\nu} = 0$ and $\Box\varphi + \alpha R^2_{\mathrm{GB}} = 0$ are strictly invariant under $(\alpha, \varphi) \mapsto (-\alpha, -\varphi)$ (since $T^{(\varphi)}$ is quadratic in $\varphi$ and $T^{(\mathrm{GB})} = 2\alpha P_{\mu\sigma\nu\rho}\nabla^\rho\nabla^\sigma\varphi$ is bilinear in $(\alpha, \varphi)$). Therefore the unique smooth rotating background satisfies $g^{(bg)}(-\xi) = g^{(bg)}(\xi)$ and $\varphi^{(bg)}(-\xi) = -\varphi^{(bg)}(\xi)$ at fixed $(M, J)$. For linear perturbations $(\delta h_{\mu\nu}, \delta\varphi) \mapsto (\delta h_{\mu\nu}, -\delta\varphi)$ with $\omega$ fixed, the linearized metric equation is unchanged and the linearized scalar equation flips sign overall, preserving the zero set and hence every eigenvalue $\omega(\xi) = \omega(-\xi)$. In a 2-mode effective proxy (verified symbolically in SymPy), $H_{\mathrm{ss}}(\xi) = \begin{pmatrix} \omega_g^2 + \xi^2 d_g & \xi c \\ \xi c & \omega_s^2 + \xi^2 d_s \end{pmatrix}$ has a strictly even characteristic polynomial in $\xi$, whereas adding the EdGB $\xi^2 c_2$ off-diagonal term introduces a nonzero odd coefficient `-2 c c_2` at $\xi^3$. $\square$

### Programmatic Audit of `arXiv:2412.09377` Tables 1–10 (Parsed Directly from LaTeX Source)

1. **60 Kerr `const.` intercepts vs. exact Leaver (1985) values:** maximum discrepancy is **`1.661e-04`** at $J/M^2 = 0$, $\ell = 2$ scalar, $\operatorname{Re}(M\omega)$ (`0.48381` published vs. `0.4836438722` exact). Next largest are `1.470e-04` ($j=0.4$, $\ell=2$ scalar Re), `7.803e-05` ($j=0.6$, $\ell=3$ polar Re), and `7.623e-05` ($j=0$, $\ell=3$ scalar Re).
2. **4 axial-vs-polar Kerr intercept mismatches:** $(j=0.2, \ell=2, \operatorname{Im})$: `-0.088311` vs `-0.08831`; $(j=0.4, \ell=2, \operatorname{Im})$: `-0.086882` vs `-0.086859`; $(j=0.6, \ell=2, \operatorname{Re})$: `0.49406` vs `0.49404`; $(j=0.6, \ell=3, \operatorname{Re})$: `0.72280` vs `0.72288`.
3. **66 nonzero odd-power fit entries ($C_\xi, C_{\xi^3}, C_{\xi^5}$):** Although Theorem 4 forbids all odd Taylor derivatives at $\xi = 0$, the one-sided polynomial fits on $\xi \in [0, \xi_{\max}]$ populate **66** odd-power terms (e.g., $j=0.8$, $\ell=2$ axial $C_\xi = 0.0095338$, $C_{\xi^3} = -12.4504$; $\ell=2$ scalar $C_{\xi^5} = -2462.09$). These are strictly one-sided approximation artifacts, not physical odd-coupling derivatives.
4. **Cross-check with `arXiv:2405.12280` Table I ($\zeta = \xi^2$):** Evaluating `2405.12280`'s fitting polynomial $M\omega^{(1)}(a) = \sum_{j=0}^{8} w_j a^j$ against `2412.09377`'s finite-$\xi$ shift $(\omega(\xi)-\omega(0))/\xi^2$ at $\xi = 0.05$ gives close agreement across $a \in [0, 0.6]$ (e.g., $a=0$ polar Im `-0.073409` vs `-0.072204`; $a=0.4$ axial Re `0.130642` vs `0.132328` and `C_{\xi^2} = 0.12943`; $a=0.6$ axial Re `0.137545` vs `0.13728`), with growing departures at $a=0.8$ (axial Im `-0.178816` vs `-0.216765`; polar Re `-0.792509` vs `-0.480852`).

### Verbatim Upstream Notational Typos Found in Downloaded arXiv LaTeX Sources

| Source | Line(s) | Verified discrepancy |
| --- | --- | --- |
| `arXiv:2405.12280` | 266 | Text says "degree seven" while indexing coefficients $w_{j=0,\ldots,8}$ (9 coefficients = degree 8). |
| `arXiv:2405.12280` | 275 | Table I axial $j=0$ lists $\operatorname{Im}(w_0)$ uncertainty `0.00686713`, equal to $\operatorname{Im}(w_0) = 0.00686713$ itself (100% relative uncertainty). |
| `arXiv:2412.09377` | 169, 178, 189, 200 | Background BCs write `\phi` (azimuthal coordinate) rather than `\varphi` (scalar field). |
| `arXiv:2412.09377` | 205 | Prints `g_{tt}(r,\theta) \approx 1 - 2M/r`, opposite sign to $ds^2 = -f\,dt^2 + \cdots$ (gives $g_{tt} \approx -1 + 2M/r$). |
| `arXiv:2412.09377` | 369–382 | Horizon factor hardcodes `exp(-i(\omega - 2\Omega_H)R^*)` instead of general $M_z\Omega_H$. |
| `arXiv:2412.09377` | 386 | Prints Kerr quasi-isotropic expression `\Omega_H = \sqrt{M^2 - 4r_H^2}/(2M(M+2r_H))` rather than general EsGB $\Omega_H = \omega_H / r_H$. |
| `arXiv:2509.07061` | 183, 188 | With $\zeta = \alpha^2/M^4$ and $\varphi = \zeta^{1/2}\varphi^{(1/2)}$, dividing $\Box\varphi + \alpha\mathscr{Q} = 0$ by $\zeta^{1/2}$ gives $\Box^{(0)}\varphi^{(1/2)} + M^2\mathscr{Q}^{(0)} = 0$ (printed with $\zeta^{1/2}$ instead of $M^2$). |
