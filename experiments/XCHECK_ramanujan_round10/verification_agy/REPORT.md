# Independent Verification Report — `experiments/XCHECK_ramanujan_round10/`

- **Verifier model**: Gemini 4 Carbon (High)
- **Date**: 2026-12-27
- **Commit under review**: `81050059bfcd08c4123fbd9e10a94d1adee790a4` (`8105005`)
- **Verdict**: **`accept_with_notes`** (all mathematical inequalities, closed coefficient formulas on `1 <= n <= 160,000`, tail bounds, perovskite identities, and tested solvable sums hold; notes cover a surviving tail-drop mutant in `h130.py`, unsupported numerical clauses in `README.md`, and non-outward decimal rounding in `TABLE.md`; no tier is set or proposed)

---

## Step 1 — Replay (`run_all.sh`)

- **Command**:
  ```bash
  taskset -c 2,3 nice -n 19 bash experiments/XCHECK_ramanujan_round10/run_all.sh
  ```
- **Artifacts saved**:
  - Committed snapshot before replay: `verification_agy/committed_snapshot/`
  - Replayed snapshot: `verification_agy/replayed_snapshot/`
  - Summary & git status: `verification_agy/step1_replay_summary.txt`
  - Full diff before restoring tracked files: `verification_agy/step1_replay_diff.patch`
- **Exit code**: `0` (duration ~36.3 s sum of script runtimes, ~40 s wall-clock).
- **Comparison against committed outputs**:
  - `git diff --stat` showed `6 files changed, 10 insertions(+), 10 deletions(-)` across `TABLE.md` and `outputs/h{115,116,117,123,130}_output.json` (all `outputs/h*_stderr.txt` remained empty and unchanged).
  - Full inspection of `step1_replay_diff.patch` confirms **every numerical enclosure, boolean flag, control count, and detail entry is byte-for-byte identical** to the committed outputs; the **only** differences are the `"seconds"` timing values (`0.9->0.3`, `19.4->19.5`, `11.2->11.9`, `3.4->2.5`, `3.9->2.1`).
  - Tracked files (`outputs/` and `TABLE.md`) were restored via `git checkout --` after archiving the replayed files in `verification_agy/replayed_snapshot/` so that no file outside `verification_agy/` remains modified.

---

## Step 2 — Wording Against Outputs & Hash Checks

### 2.1 Hash verification (`SOURCE_SHA256.txt`, `SHA256SUMS`, `frozen_sha256.tsv`)

- **Command**:
  ```bash
  taskset -c 2,3 nice -n 19 bash -c 'cd experiments/XCHECK_ramanujan_round10 && sha256sum -c SOURCE_SHA256.txt'
  ```
- **Results**:
  - `SOURCE_SHA256.txt`: **8 / 8 `OK`** (`h115.py`, `h116.py`, `h117.py`, `h123.py`, `h130.py`, `round10_lib.py`, `round5_lib.py`, `round6_lib.py`).
  - Root `SHA256SUMS` entries for `experiments/XCHECK_ramanujan_round10/*`: **29 / 29 `OK`**.
  - `hypotheses/frozen_sha256.tsv`: **5 / 5 `OK`** for both `sha256_file_at_freeze` (matches the exact prefix of each `hypotheses/H*.md` up to the blank line before `## Result`, as well as the hash quoted inside each `## Result` section) and `sha256_statement_text` (matches the `## Statement` body).

### 2.2 `TABLE.md` vs `outputs/h*_output.json`

- Every row and numerical entry in `TABLE.md` comes directly from `outputs/h{115,116,117,123,130}_output.json` via `make_table.py`. All boolean verdicts (`ok`, `side of 1`, `rule agrees`), case counts, control failure counts, root lists, layer indices, and first-eight perovskite site coefficients match the JSON files.
- **Defect found in `TABLE.md` / `make_table.py` (Minor — non-outward decimal formatting labeled `enclosure`)**:
  - `make_table.py` formats `"enclosures (display)"` using Python round-to-nearest `f"[{pair[0]:.{k}f} ; {pair[1]:.{k}f}]"` (`k=5` for `S_*`, `k=6` for `D_Leech`) rather than outward directed rounding, under the column header `enclosure`.
  - Concretely, for `S_col(2.530)`, the JSON interval `[1.0010503246313014, 1.0010549932952255]` is printed in `TABLE.md` as `[1.00105 ; 1.00105]` — a singleton `{1.00105}` that is **strictly disjoint** from the actual certified interval (`1.00105 < 1.0010503246...`).
  - Similarly, `S_col(2.531)` (`[0.999625968820418, 0.9996305902453497]`) collapses to `[0.99963 ; 0.99963]` (a strict subset rather than an enclosure), and `D_Leech(13.411)` (`[1.0000358361..., 1.0000666619...]`) rounds its lower bound **up** to `1.000036`.
  - The `< 1` / `> 1` decisions themselves are unaffected because they are evaluated before string formatting (and inside the scripts in exact `RI` arithmetic).

### 2.3 `README.md` numerical sentences not supported by `outputs/h*_output.json`

`README.md` line 15 explicitly claims:
> `` `TABLE.md` is generated from them by `make_table.py`; every number below is in `TABLE.md` or in an output file. ``

Comparing every numerical sentence of `README.md` against `outputs/h*_output.json` and `TABLE.md`, the primary inequalities and counts (`S_nacl`, `S_col`, `S_tri3`, `S_cscl`, `S_zns`, `D_Leech`, `8` agreeing / `3` differing in `h123.py`) **are** supported by the JSON outputs, **except** the following numerical sentences/clauses in `README.md` which are **not** supported by `outputs/h*_output.json` (nor `TABLE.md`), relying instead on script source code or external repository files:

1. **`README.md` line 15**: *"every number below is in `TABLE.md` or in an output file."* — Refuted by items 2–8 below.
2. **`README.md` line 30 (Item 1)**: *"by rational intervals (128 fractional bits) with a two-sided tail."* — The number `128` (`P = 128` in `round6_lib.py`) does not appear in `TABLE.md` or any `outputs/h*_output.json`.
3. **`README.md` lines 34–36 (Item 2)**: *"(a_tri3 = (3 r'(n) - r_3(n))/2 with r' the representation numbers of the sublattice x + y + z = 0 mod 3)"* — Neither this formula nor `r'(n)` is present or tested in `outputs/h116_output.json` (nor in `h116.py`, which uses the residue-mod-3 closed form).
4. **`README.md` lines 39–41 (Item 3)**: *"F32/E2_exact has margins positive at 2.363 and 2.2065 and negative one grid step lower with the cube-comparison tail; the tail here is tighter."* — `outputs/h117_output.json` contains only a string note `"certified 2.363 (CsCl) and 2.2065 (ZnS, diamond); float 2.3615 and 2.19553"` and evaluates `S_zns(2.2065)` with `round10_lib.tail3`; it does not compute or output `F32/E2_exact`'s margins, grid step (`0.0005`), `S_cscl(2.363)`, or the cube-comparison tail (which live externally in `experiments/F32_dominance/E2_exact/output.txt`).
5. **`README.md` lines 42–43 (Item 3)**: *"ZnS and diamond have the same |a(n)|, so the same bound serves both."* — Neither `h117.py` nor `outputs/h117_output.json` defines diamond or verifies `|a_diamond(n)| = |a_zns(n)|` for any `n`.
6. **`README.md` lines 44–46 (Item 4)**: *"with N(2m) = (65520/691)(sigma_11(m) - tau(m)) and Deligne's bound |tau(m)| <= d(m) m^(11/2) <= 2 m^6 in the tail"* — The constants `65520/691`, `11`, `11/2`, and `2 m^6` appear in `h130.py`, not in `outputs/h130_output.json` or `TABLE.md` (`h130_output.json` only records `"N(2) = 0, N(4) = 196560, N(6) = 16773120": true` and the enclosures of `D`).
7. **`README.md` lines 48–49 (Item 5)**: *"For n <= 400, in doubled coordinates: b_A = 6 a_col - 2 a_nacl, b_B = 12 a_col + 4 a_nacl, b_O = 2 a_col + 2 a_nacl"* — `outputs/h115_output.json` records `"ok": true` and the first eight values `b_A(1..8)`, `b_B(1..8)`, `b_O(1..8)`, plus the negative control key `"K3 b_O = 2 a_col - 2 a_nacl": false`, **without ever outputting the linear-combination coefficients `(6, -2)`, `(12, 4)`, `(2, 2)`** (or `a_col(1..8)`, `a_nacl(1..8)`). Thus the JSON output alone does not specify which linear combinations were verified.
8. **`README.md` lines 66–68 ("Not done, not shown")**: *"they were compared with a direct enumeration only for n <= 400 (NaCl, col, tri3) and n <= 1200 (CsCl, ZnS), by other scripts of the same round (H110, H111, H114) that are not copied here."* — Explicitly disclosed as external to `outputs/*.json`.

---

## Step 3 — Independent Coefficient Enumeration & 256-bit Arb Partial Sums

- **Script & outputs**:
  - Script: `verification_agy/step3_recompute.py` (zero imports from producer code; uses `/mnt/data/xdev-cache/venv-arb/bin/python3` with `python-flint` 256-bit `arb` and `fmpz_poly`, importing only the lab's `experiments/F32_dominance/E2_exact/coef.py`).
  - Command:
    ```bash
    taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -u experiments/XCHECK_ramanujan_round10/verification_agy/step3_recompute.py | tee experiments/XCHECK_ramanujan_round10/verification_agy/step3_output.txt
    ```
  - Saved results: `verification_agy/step3_output.txt`, `verification_agy/step3_results.json` (runtime: `137.14 s`, exit code `0`).

### 3.1 Direct enumeration vs. producer's closed formulas (`1 <= n <= 160,000`)

1. **Two-tier independent 3D enumeration**:
   - **Literal point-by-point 3D ball enumeration** (`1 <= n <= 3,600 = 60^2`, calling `coef.py`'s `q()` on every lattice vector `(x, y, z)` for `nacl`, `cscl`, `zns`, `(-1)**((x+y)&1)` for `col`, `cos(2*pi*(x+y+z)/3)` in exact half-integers for `tri3`, and F41's sublattice indicator for `diamond`).
   - **Exact 1D residue-class generating polynomials (`fmpz_poly`)** over `[-400, 400]^3` for **`1 <= n <= 160,000 = 400^2`** (~7.93x the producer's `N = 20,164`, **400x** the producer's `n <= 400` check for `nacl`/`col`/`tri3`, and **133x** the producer's `n <= 1,200` check for `cscl`/`zns`).
   - Internal check: the literal point-by-point loop and exact `fmpz_poly` enumeration agree **identically (`0` differences)** across all 6 structures on `1 <= n <= 3,600`.
2. **Comparison of `|a_X(n)|` with producer's closed formulas (`h116.py`, `h117.py`) on `1 <= n <= 160,000`**:
   - **`nacl`** (`|a(n)| = r_3(n)`): **first disagreement = `None`** (`1 <= n <= 160,000`).
   - **`col`** (`|a(n)| = r_3(n) * (1, 1/3, 1/3, 1)[n mod 4]`): **first disagreement = `None`** (`1 <= n <= 160,000`).
   - **`tri3`** (`r_3(n)/2` for `n = 1 mod 3`, `r_3(n)/4` for `n = 2 mod 3`, `|9 r_3(n/9) - r_3(n)|/8` for `3 | n`): **first disagreement = `None`** (`1 <= n <= 160,000`).
   - **`cscl`** (`[4 | n] r_3(n/4) + [n = 3 mod 8] r_3(n)`): **first disagreement = `None`** (`1 <= n <= 160,000`).
   - **`zns`** (`[8 | n] r_3(n/4) + [n = 3 mod 8] r_3(n)/2`): **first disagreement = `None`** (`1 <= n <= 160,000`).
   - **`|a_diamond(n)| == |a_zns(n)|`** (untested by `h117.py`, asserted in `README.md`): **first disagreement = `None`** (`1 <= n <= 160,000`), and algebraically exact for all `n >= 1` because `8 | n` and `n = 3 mod 8` have disjoint supports where `a_zns` has constant signs `+1` and `-1` respectively.
3. **Algebraic verification of the closed formulas for all `n >= 1`**:
   - For `col`, every integer square is `0` or `1 mod 4`, so the number of odd coordinates `k in {0,1,2,3}` of `(x,y,z)` equals `(x^2+y^2+z^2) mod 4 = n mod 4` identically. Symmetrizing `(-1)^(x+y)` over coordinate permutations on shell `n` yields `(((-1)^(x+y) + (-1)^(y+z) + (-1)^(z+x))/3) = (+1, -1/3, -1/3, +1)[k]`, proving `|a_col(n)|` for all `n`.
   - For `tri3`, squares mod 3 lie in `{0, 1}`. For `n = 1 mod 3`, permutations of `(+-1, 0, 0) mod 3` never sum to `0 mod 3`, giving `a(n) = -r_3(n)/2`. For `n = 2 mod 3`, flipping the sign of one of the two nonzero-mod-3 coordinates pairs `0 mod 3` with `!= 0 mod 3` 1-to-1, giving `r'(n) = r_3(n)/2` and `a(n) = +r_3(n)/4`. For `3 | n`, vectors are either in `(3Z)^3` (`r_3(n/9)` vectors, all `x+y+z = 0 mod 3`) or have all three coordinates `!= 0 mod 3` (hence `!= 0` in `Z`, so the 8 sign flips `(+-|x|, +-|y|, +-|z|)` are distinct and hit `x+y+z = 0 mod 3` on `2/8 = 1/4` of each octant orbit), giving `r'(n) = r_3(n/9) + (r_3(n) - r_3(n/9))/4` and `a(n) = (3 r'(n) - r_3(n))/2 = (9 r_3(n/9) - r_3(n))/8` for all `3 | n`.
4. **Leech lattice vector counts (`1 <= m <= 10,000`)**:
   - Computed independently via `Theta_Leech(q) = E_4(q)^3 - 720 Delta(q)` (`E_4 = 1 + 240 sum sigma_3(m) q^m`, `Delta` via Euler's pentagonal series to the 24th power) and compared with `(65520/691)(sigma_11(m) - tau(m))`: **exact equality and non-negativity for all `1 <= m <= 10,000`**, with `N(2)=0`, `N(4)=196560`, `N(6)=16773120`.

### 3.2 Certified 256-bit Arb partial sums (rigorous lower bounds, no tail assumptions)

Because every summand `|a_X(n)| n^(-sigma)` and `N(2m) (m/2)^(-sigma)` is non-negative, any finite partial sum is a **rigorous lower bound** on `S_X(sigma)` or `D_Leech(sigma)`. Choosing `N = 160,000 = 400^2` (and `M = 10,000` for Leech) suffices to push **every single `> 1` claim strictly above `1` by finite partial sum alone** (even for `tri3(1.945)` and `zns(2.195)`, whose partial sums at the producer's `N = 20,164` were still `< 1`):

| Quantity | Claim | Partial sum at `N = 20,164` (`M = 4,000`) | Partial sum at `N = 160,000` (`M = 10,000`) | `1 - partial(160,000)` (`M=10,000`) | Rigorous verdict from partial sum alone |
|---|---|---|---|---|---|
| `S_nacl(2.289)` | `> 1` | `[1.000313752 +/- 4.91e-10]` | `[1.000742712 +/- 8.64e-11]` | `[-0.0007427121 +/- 1.37e-11]` | **Confirmed `> 1`** (already at `N=20,164`) |
| `S_nacl(2.290)` | `< 1` | `[0.9986820243 +/- 1.16e-11]` | `[0.9991064293 +/- 2.64e-11]` | **`+0.0008935707`** (`+/- 2.64e-11`) | Below `1` by `8.936e-4` (needs upper tail) |
| `S_col(2.530)` | `> 1` | `[1.000996454 +/- 4.64e-10]` | `[1.001045984 +/- 8.23e-11]` | `[-0.001045984 +/- 8.23e-11]` | **Confirmed `> 1`** (already at `N=20,164`) |
| `S_col(2.531)` | `< 1` | `[0.9995726833 +/- 1.52e-11]` | `[0.9996216905 +/- 6.37e-12]` | **`+0.0003783095`** (`+/- 6.36e-12`) | Below `1` by `3.783e-4` (needs upper tail) |
| `S_tri3(1.945)` | `> 1` | `[0.9974374020 +/- 4.00e-11]` | `[1.006787271 +/- 4.61e-12]` | `[-0.006787271 +/- 4.61e-12]` | **Confirmed `> 1`** at `N=160,000` (tail-free!) |
| `S_tri3(1.955)` | `< 1` | `[0.9722845574 +/- 4.54e-11]` | `[0.9806782053 +/- 2.62e-11]` | **`+0.01932179`** (`+/- 4.73e-9`) | Below `1` by `1.932e-2` (needs upper tail) |
| `S_cscl(2.361)` | `> 1` | `[1.000013273 +/- 4.40e-10]` | `[1.000512603 +/- 2.54e-10]` | `[-0.0005126033 +/- 4.66e-11]` | **Confirmed `> 1`** (already at `N=20,164`) |
| `S_cscl(2.362)` | `< 1` | `[0.9987110124 +/- 3.76e-11]` | `[0.9992055935 +/- 2.77e-11]` | **`+0.0007944065`** (`+/- 2.77e-11`) | Below `1` by `7.944e-4` (needs upper tail) |
| `S_zns(2.195)` | `> 1` | `[0.9978702808 +/- 4.57e-11]` | `[1.000320138 +/- 3.09e-10]` | `[-0.0003201383 +/- 8.53e-12]` | **Confirmed `> 1`** at `N=160,000` (tail-free!) |
| `S_zns(2.196)` | `< 1` | `[0.9958740376 +/- 1.54e-11]` | `[0.9983004691 +/- 4.21e-11]` | **`+0.001699531`** (`+/- 5.80e-11`) | Below `1` by `1.700e-3` (needs upper tail) |
| `D_Leech(13.411)` | `> 1` | `[1.000035836 +/- 1.37e-10]` | `[1.000058179 +/- 2.71e-10]` | `[-5.817927e-5 +/- 5.8e-15]` | **Confirmed `> 1`** (already at `M=4,000`) |
| `D_Leech(13.412)` | `< 1` | `[0.9990808202 +/- 1.28e-11]` | `[0.9991029861 +/- 8.15e-12]` | **`+0.0008970139`** (`+/- 8.15e-12`) | Below `1` by `8.970e-4`; with Arb Deligne tail `[0.9991113652 +/- 4.01e-11] < 1` |

---

## Step 4 — Mathematical & Numerical Audit of `round10_lib.tail3`

### 4.1 Mathematical validity argument

`round10_lib.tail3(s, root, m, dens_lo, dens_hi, w_lo_at, w_hi_at)` is a **valid rigorous two-sided enclosure** of $\sum_{n > N} |a_X(n)| n^{-s}$ ($N = \text{root}^2 = 142^2$, $s > 3/2$) for all five materials. Proof by checking each link:

1. **Coset ball-counting inequality (T2)**:
   - For any coset $K = c_0 + (m\mathbb{Z})^3$ and radius $R = \sqrt{x} > c := \frac{17321}{10000} \cdot \frac{m}{2} > \frac{\sqrt{3}}{2} m$ (since $17321^2 = 300{,}017{,}041 > 3 \cdot 10^8$), the pairwise-disjoint half-open cubes $v + [-m/2, m/2)^3$ of volume $m^3$ centered at $\{v \in K : |v| \le R\}$ each have diameter $m\sqrt{3} < 2c$.
   - Hence their union is contained in $B(0, R + c)$ and covers $B(0, R - c)$ (with $R - c > 0$ since $\text{root} = 142$ or $71$ exceeds $c \le 3.4642$ for $m \le 4$), yielding:
     $$\frac{4\pi}{3 m^3}(R - c)^3 \le \#\{v \in K : |v| \le R\} \le \frac{4\pi}{3 m^3}(R + c)^3.$$
   - Note that replacing exact $\frac{m\sqrt{3}}{2}$ by the slightly larger `c = SQRT3_UP * m / 2` simultaneously **increases** $(R + c)^3$ and **decreases** $(R - c)^3$, so both inequalities remain valid in the outward direction.
2. **Non-negative class weights $\omega_{\text{lo}}, \omega_{\text{hi}} : (\mathbb{Z}/m\mathbb{Z})^3 \to \mathbb{Q}_{\ge 0}$, densities, and origin ($n = 0$) accounting**:
   - Crucially, $\#\{v \in K : |v| \le \sqrt{N}\}$ counts **all** vectors in the ball $|v|^2 \le N$, **including the origin $v = (0,0,0)$ ($n = 0$)**. Thus partial summation requires `w_hi_at` $= \sum_{0 \le n \le N} w_{\text{hi}}(n)$ and `w_lo_at` $= \sum_{0 \le n \le N} w_{\text{lo}}(n)$ to be the **exact** cumulative sums of the class weights from $n = 0$ to $N$:
     - **`nacl`** ($m = 1$, $1$ class): $\omega \equiv 1$, mean density $1/1 = 1$. At $n = 0$, `ABS["nacl"][0] = r3[0] = 1 = \omega(0,0,0)`. Exact for all $n \ge 0$.
     - **`col`** ($m = 2$, $8$ classes): define $\omega(v \bmod 2) = (1, 1/3, 1/3, 1)[k]$ where $k = (x \bmod 2)+(y \bmod 2)+(z \bmod 2) \in \{0,1,2,3\}$. Because $k \equiv x^2+y^2+z^2 = n \pmod 4$ and $k \in \{0,1,2,3\}$, $k = n \bmod 4$ identically on $\mathbb{Z}^3$, so $\sum_{|v|^2=n} \omega(v \bmod 2) = r_3(n) K_{\text{col}}[n \bmod 4] = |a_{\text{col}}(n)|$ for all $n \ge 0$ (including $n=0$: $\omega(0,0,0)=1=$ `ABS["col"][0]`). Mean density over the 8 classes: $\frac{1\cdot 1 + 3\cdot (1/3) + 3\cdot (1/3) + 1\cdot 1}{8} = \frac{4}{8} = \frac{1}{2}$.
     - **`tri3`** ($m = 3$, $27$ classes): partition $(\mathbb{Z}/3\mathbb{Z})^3$ by the number $z_0$ of $0 \bmod 3$ coordinates: $z_0=3$ ($1$ class, $(0,0,0)$), $z_0=2$ ($6$ classes, $n \equiv 1 \pmod 3$), $z_0=1$ ($12$ classes, $n \equiv 2 \pmod 3$), $z_0=0$ ($8$ classes, $\{\pm 1\}^3$, $n \equiv 0 \pmod 3$).
       - For $3 \mid n$ ($n \ge 1$), Step 3 showed $a_{\text{tri3}}(n) = \frac{9 r_3(n/9) - r_3(n)}{8} = r_3(n/9) - \frac{r_3(n) - r_3(n/9)}{8}$. Since $3\mathbb{Z}^3 \subset \mathbb{Z}^3$ implies $0 \le r_3(n/9) \le r_3(n)$, both $A = r_3(n/9) \ge 0$ and $B = (r_3(n) - r_3(n/9))/8 \ge 0$, so by the triangle inequality:
         $$0 \le |a_{\text{tri3}}(n)| = |A - B| \le A + B = r_3(n/9) + \frac{r_3(n) - r_3(n/9)}{8}.$$
       - Setting $\omega_{\text{hi}} = (1, 1/2, 1/4, 1/8)$ on $(z_0 = 3, 2, 1, 0)$ gives exact shell sums $\sum_{|v|^2=n} \omega_{\text{hi}}(v \bmod 3) = \text{TRI\_HI}[n]$ for **all** $n \ge 0$ (at $n=0$, $\omega_{\text{hi}}(0,0,0) = 1 = \text{TRI\_HI}[0]$) and mean density $\frac{1\cdot 1 + 6\cdot (1/2) + 12\cdot (1/4) + 8\cdot (1/8)}{27} = \frac{8}{27}$.
       - Setting $\omega_{\text{lo}} = (0, 1/2, 1/4, 0)$ on $(z_0 = 3, 2, 1, 0)$ gives exact shell sums $\text{TRI\_LO}[n]$ for **all** $n \ge 0$ (at $n=0$, $\omega_{\text{lo}}(0,0,0) = 0 = \text{TRI\_LO}[0]$) and mean density $\frac{0 + 3 + 3 + 0}{27} = \frac{6}{27}$.
     - **`cscl`** ($m = 2$, $8$ classes): $\omega = 1$ on $(0,0,0)$ and $(1,1,1) \bmod 2$, $0$ elsewhere. Since $x^2+y^2+z^2 \equiv 0 \pmod 4 \iff x,y,z$ all even, and $x^2+y^2+z^2 \equiv 3 \pmod 8 \iff x,y,z$ all odd, $\sum_{|v|^2=n} \omega(v \bmod 2) = [4 \mid n] r_3(n/4) + [n \equiv 3 \pmod 8] r_3(n) = \text{ABS["cscl"]}[n]$ for all $n \ge 0$ (at $n=0$, $\omega(0,0,0) = 1 = \text{ABS["cscl"]}[0]$). Mean density: $2/8 = 1/4$.
     - **`zns` and the weight `1/2`** ($m = 4$, $64$ classes): in $(\mathbb{Z}/4\mathbb{Z})^3$, the even Zn sublattice $2 D_3$ occupies $4$ classes ($(0,0,0), (0,2,2), (2,0,2), (2,2,0)$) and accounts for all vectors on shells $8 \mid n$ (count $r_3(n/4)$). The odd S sublattice $2 D_3 + (1,1,1)$ occupies $4$ of the $8$ all-odd classes $\{1,3\}^3$ (those with $x+y+z \equiv 3 \pmod 4$), while $-v$ maps them bijectively onto the other $4$ all-odd classes ($x+y+z \equiv 1 \pmod 4$) on every shell $n \equiv 3 \pmod 8$. Consequently, assigning weight $1$ to $2 D_3$ ($4$ classes) and weight $1/2$ to all $8$ odd classes $\{1,3\}^3$ (or equivalently weight $1$ to the $4$ classes $2 D_3 + (1,1,1)$ and $0$ to the other $4$ odd classes) produces the exact shell sum $[8 \mid n] r_3(n/4) + [n \equiv 3 \pmod 8] r_3(n)/2 = |a_{\text{zns}}(n)|$ for all $n \ge 0$ (at $n=0$, $\omega(0,0,0) = 1 = \text{ABS["zns"]}[0]$), with mean density $\frac{4\cdot 1 + 8\cdot (1/2)}{64} = \frac{8}{64} = \frac{1}{8}$.
3. **Abel partial summation (T3) and outward interval rounding**:
   - Because $W_{\bullet}(M) = O(M^{3/2})$ and $s > 3/2$, $W_{\bullet}(M) M^{-s} \to 0$ as $M \to \infty$, so $\sum_{n > N} w_{\bullet}(n) n^{-s} = \int_N^\infty s x^{-s-1} W_{\bullet}(x)\,dx - N^{-s} W_{\bullet}(N)$ with equality.
   - Expanding $(\sqrt{x} \pm c)^3 = x^{3/2} \pm 3 c x + 3 c^2 x^{1/2} \pm c^3$ and integrating against $s x^{-s-1}\,dx$ on $[N, \infty)$ for $s > 3/2$ gives the exact four terms `main`, `t1`, `t2`, `t3` in `tail3`, with outward `RI` rounding on both `lo.lo` and `up.hi`.

### 4.2 Numerical verification on blocks `(71^2, 142^2]` and `(142^2, 400^2]` + independent Arb upper bounds

- **Command**:
  ```bash
  taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -u experiments/XCHECK_ramanujan_round10/verification_agy/step4_tail_check.py | tee experiments/XCHECK_ramanujan_round10/verification_agy/step4_output.txt
  ```
- **Saved results**: `verification_agy/step4_output.txt`, `verification_agy/step4_results.json` (runtime: `51 s`, exit code `0`).
- **Block test results (`15 / 15` `(material, sigma)` pairs pass on BOTH blocks)**:
  - Not only does `tail3(N_1).hi` exceed the exact block sum on $(N_1, N_2]$, the **sharper implied block upper bound** $\text{UB}(N_1, N_2) := \text{tail3}(N_1).\text{hi} - \text{tail3}(N_2).\text{lo}$ strictly exceeds our exact 256-bit Arb sum on $(N_1, N_2]$, and the implied block lower bound $\text{LB}(N_1, N_2) := \text{tail3}(N_1).\text{lo} - \text{tail3}(N_2).\text{hi}$ lies strictly below it, on both $(71^2, 142^2]$ and $(142^2, 400^2]$. Representative rows at the `< 1` abscissas:

| Material & $\sigma$ | Block $(71^2, 142^2]$: `LB < exact < UB` | Block $(142^2, 400^2]$: `LB < exact < UB` | Independent 256-bit Arb upper bound on $S(\sigma)$ at $N = 400^2$ |
|---|---|---|---|
| `nacl` (`2.290`) | `0.0059175 < 0.0062923 < 0.0066725` | `0.0024888 < 0.0025464 < 0.0026045` | **`0.9992096542 < 1`** |
| `col` (`2.531`) | `0.0003105 < 0.0003530 < 0.0003970` | `0.0000932 < 0.0000980 < 0.0001029` | **`0.9996283555 < 1`** |
| `tri3` (`1.955`) | `0.0126474 < 0.0362662 < 0.0578631` | `0.0148663 < 0.0251809 < 0.0335681` | **`0.9865958062 < 1`** |
| `cscl` (`2.362`) | `0.0007209 < 0.0008179 < 0.0009179` | `0.0002818 < 0.0002953 < 0.0003092` | **`0.9993065515 < 1`** |
| `zns` (`2.196`) | `0.0014192 < 0.0018515 < 0.0023071` | `0.0007937 < 0.0008695 < 0.0009477` | **`0.9990690336 < 1`** |

All five `< 1` dominance claims are therefore **independently confirmed in 256-bit Arb** as well.

---

## Step 5 — Mutation Testing on Copies of Scripts Under Review

- **Command**:
  ```bash
  taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -u experiments/XCHECK_ramanujan_round10/verification_agy/step5_mutants.py | tee experiments/XCHECK_ramanujan_round10/verification_agy/step5_output.txt
  ```
- **Saved artifacts**: `verification_agy/mutants/m{1,2,3,4}_*.py`, `verification_agy/step5_output.txt`, `verification_agy/step5_results.json`.

| Mutant copy (in `verification_agy/mutants/`) | Mutation | Internal exit code / `ok` / controls | Killed internally? | Detected by Step 3 recomputation? | Explanation |
|---|---|---|---|---|---|
| `m1_h117_zns_density_quarter.py` | Change `TAIL["zns"]` class density from `F(1, 8)` to `F(1, 4)` (omitting `1/2` weight on odd cosets) | `rc = 1`, `ok = False`, `cf = 3/3`, `consistent("zns at 2.2") = False` | **Yes** (`rc = 1`) | **Yes** | Doubling the asymptotic ball density makes `tail(71)` disagree with `exact(71^2..142^2) + tail(142)` and pushes `S_zns(2.196)` above `1`. |
| `m2_h117_drop_tail_in_S.py` | Drop `+ tail(x, s, ROOT)` from final quantity `S(x, s)` in `h117.py` | `rc = 2`, `ok = False`, `cf = 3/3`, `consistent = True` | **Yes** (`rc = 2`, via `ok=False`) | **Yes** (`1.0003201 > 0.9978703`) | Notably, `consistent()` and `K1..K3` **miss** this bug because `consistent()` calls `tail()` directly rather than `S()`. However, at `N = 20,164` the un-tailed partial sum `S_zns(2.195)` is `0.99787 < 1`, tripping `1 < S_zns(2.195)` (`rc = 2`), and Step 3's partial sum at `N = 160,000` (`1.0003201`) strictly exceeds the mutant's upper bound. |
| `m3_h116_drop_shell_n2.py` | Drop shell `n = 2` in `S(x, s)` in `h116.py` (`partial(x, s, 3, N)`) | `rc = 1`, `ok = False`, `cf = 1/4` | **Yes** (`rc = 1`) | **Yes** | Negative controls `K1`, `K2`, `K3` immediately fail to reject (`controls_failed` drops from `4/4` to `1/4`). |
| `m4_h130_drop_tail_in_D.py` | Drop `+ tail.hi` from final quantity `D(s)` in `h130.py` (`return RI(acc.lo, acc.hi)`) | **`rc = 0`, `ok = True`, `cf = 3/3`** | **NO (SURVIVES!)** | **Yes** (`0.99910299 > 0.99908082`) | **Surviving internal-control mutant** (control-coverage gap in `h130.py`): unlike `h116.py` and `h117.py`, `h130.py` has **no two-cutoff consistency check** on its tail bound, and at `M = 4,000` the true tail (`~3.055e-5`) is ~30x smaller than `1 - D(13.412) ~ 9.19e-4`, so `d412 < 1` and `K1..K3` all continue to pass. **Refutation by Step 3 computation**: our rigorous 256-bit Arb partial-sum lower bound at `M = 10,000` gives `D_Leech(13.412) >= 0.9991029861`, which **strictly exceeds** Mutant M4's claimed upper bound `0.9990808202` by `2.217e-5`. |

---

## Step 6 — Independent Verification of `h115.py` (Perovskite) and Three Rows of `h123.py`

- **Command**:
  ```bash
  taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -u experiments/XCHECK_ramanujan_round10/verification_agy/step6_h115_h123.py | tee experiments/XCHECK_ramanujan_round10/verification_agy/step6_output.txt
  ```
- **Saved results**: `verification_agy/step6_output.txt`, `verification_agy/step6_results.json` (exit code `0`).

### 6.1 Perovskite site sums (`h115.py`, cross-checked against `experiments/F47_cristaux_charges/facts.py`)

- Enumerated ideal cubic $ABO_3$ perovskite directly in doubled coordinates ($A$ charge $+2$ at $(2\mathbb{Z})^3$, $B$ charge $+4$ at $(2\mathbb{Z}+1)^3$, $O$ charge $-2$ at all three edge/face cosets $(1,1,0)$, $(1,0,1)$, $(0,1,1) \bmod 2$ — matching `experiments/F47_cristaux_charges/facts.py` multiplied by the origin charge $q_x$) for `1 <= n <= 100` and `1 <= n <= 400`:
  - `b_A(n) == 6 a_col(n) - 2 a_nacl(n)`: **True** for all `1 <= n <= 100` (and `1 <= n <= 400`); `b_A(1..8) = [0, -48, 64, 24, 0, -96, 0, 48]`.
  - `b_B(n) == 12 a_col(n) + 4 a_nacl(n)`: **True** for all `1 <= n <= 100` (and `1 <= n <= 400`); `b_B(1..8) = [-48, 0, 64, 96, -192, 0, 0, 192]`.
  - `b_O(n) == 2 a_col(n) + 2 a_nacl(n)`: **True** for all `1 <= n <= 100` (and `1 <= n <= 400`), and identical across all **three** oxygen sublattice sites `(1,1,0)`, `(1,0,1)`, `(0,1,1)`; `b_O(1..8) = [-16, 16, 0, 24, -64, 32, 0, 48]`.
  - Generating function `sum_{n=1}^{400} b_O(n) q^n == 4 theta_4(q)^2 theta_3(q^4) - 4`: **True** (verified via FLINT `fmpz_poly`).

### 6.2 Three solvable rows of `h123.py` (`1 <= n <= 200`)

1. **`kagome q = 0`** (enumerated directly on $A_2 \setminus 2 A_2$ from sublattice $(1,0) \bmod 2$ with $120^\circ$ inner products $+1$ on $(1,0)$ and $-1/2$ on $(0,1), (1,1)$):
   - Exact match `a(n) == -2 e_3(n) + 8 e_3(n/4)` for all `1 <= n <= 200`, confirming factor $N(X) = -2 + 8 X^2$ in $X = 2^{-s}$ ($p = 2$, roots $\pm 1/2$, zero heights $\{0, 1\} \bmod 2$ in units of $\pi / \ln 2$).
   - First nonzero shells: $(1, -2), (3, -2), (4, 6), (7, -4)$. Under F29 Rule A (tested by `h123.py`), $n_2/n_1 = 3$ is not a power of $2$, so the rule disagrees (`False`). *(Contextual note: under F29 Rule B — first shell of opposite sign, $n_2 = 4$ with $a(4) = +6$ — the ratio is $4/1 = 2^2$ with opposite signs, which would agree.)*
2. **`uncharged D4`** (enumerated directly by 4D loop over $\{(x_1,x_2,x_3,x_4) \in \mathbb{Z}^4 : \sum x_i \text{ even},\, \sum x_i^2 = 2m\}$ for `1 <= m <= 200`):
   - Exact match `a(m) == 24 sigma_1(m) - 48 sigma_1(m/2)` for all `1 <= m <= 200` (and proved for all $m \ge 1$ from Jacobi's $r_4(2m) = 8 \sum_{d \mid 2m, 4 \nmid d} d$), confirming factor $N(X) = 24 - 48 X$ in $X = 2^{-s}$ ($p = 2$, sole root $1/2 > 0$, zero heights $0 \bmod 2$ in units of $\pi / \ln 2$).
   - First nonzero shells: $(1, 24), (2, 24), (3, 96), (4, 24)$. Because $a(1) > 0$ and $a(2) > 0$ have the same sign, the two-layer rule shifts by half a period to $1 \bmod 2$, disagreeing (`False`) with the true root $1/2 > 0$.
3. **`CuO2 from Cu`** (Lieb lattice on $\mathbb{Z}^2$ in doubled coordinates: $\mathrm{Cu}(+2)$ at `(even, even)`, $\mathrm{O}(-1)$ at mixed parity, vacant `(odd, odd)`):
   - Exact match `a(n) == -8 e_4(n) + 8 e_4(n/2) + 16 e_4(n/4)` for all `1 <= n <= 200`, confirming factor $N(X) = -8 + 8 X + 16 X^2 = 16(X - 1/2)(X + 1)$ in $X = 2^{-s}$ ($p = 2$, roots $+1/2$ and $-1$, zero heights $\{0, 1\} \bmod 2$ in units of $\pi / \ln 2$).
   - First nonzero shells: $(1, -8), (4, 16), (5, -16), (8, 16)$. Here $n_2 / n_1 = 4 = 2^2$ with opposite signs, giving multiples of $2\pi / \ln 4 = \pi / \ln 2$ (`{0, 1} mod 2`), agreeing (`True`).

---

## Defects Found (Ranked by Severity)

None of the defects below falsifies any mathematical inequality or identity claimed by `h115.py`–`h130.py`, which is why the verdict is **`accept_with_notes`** rather than `reject`.

1. **[D1 — Medium: Control-coverage gap on tail inclusion (`h130.py` surviving mutant, `h116.py`/`h117.py` indirect tail check)]**
   - In `h130.py`, deleting `+ tail.hi` from `D(s)` (`verification_agy/mutants/m4_h130_drop_tail_in_D.py`) **survives every internal check and control** (`exit code 0`, `ok = True`, `controls_failed = 3/3`), because `h130.py` has no two-cutoff tail consistency check (`M'` vs `M`), unlike `h116.py` and `h117.py`. (Our independent `M = 10,000` partial sum in Step 3 refutes the mutant and confirms `h130.py`'s actual tail is valid.)
   - In `h116.py` and `h117.py`, `consistent()` invokes `tail()` directly rather than testing `S(x, s)` at two cutoffs, so deleting `+ tail(...)` inside `S(x, s)` (`m2_h117_drop_tail_in_S.py`) still passes `consistent()` and `K1..K3` (caught in `h117.py` only because `S_zns(2.195)` without tail happens to fall below `1` at `N = 142^2`).
2. **[D2 — Low/Medium: False provenance meta-claim in `README.md` line 15 and omission of `h115.py` linear-combination coefficients from `outputs/h115_output.json`]**
   - `README.md` line 15 states *"every number below is in `TABLE.md` or in an output file"*, yet 7 numerical clauses below line 15 are absent from `outputs/h*_output.json` and `TABLE.md` (listed in Section 2.3).
   - Most notably, `outputs/h115_output.json` reports `"ok": true` without recording the tested coefficients `(6, -2)`, `(12, 4)`, `(2, 2)`, and `h117.py` / `outputs/h117_output.json` never tests the `README.md` claim `|a_diamond(n)| = |a_zns(n)|` (which we verified independently for `1 <= n <= 160,000` and algebraically in Step 3).
3. **[D3 — Low: Non-outward decimal rounding under column header `enclosure` in `TABLE.md` / `make_table.py`]**
   - `make_table.py` formats `"enclosures (display)"` with round-to-nearest `:.5f` / `:.6f` instead of directed outward rounding. As a result, `TABLE.md` prints `S_col(2.530)` as `[1.00105 ; 1.00105]`, which is **strictly disjoint** from the certified JSON interval `[1.0010503246313014, 1.0010549932952255]`, and rounds the lower endpoint of `D_Leech(13.411)` upward (`1.0000358... -> 1.000036`).
4. **[D4 — Informational: Ambiguous naming of "the two-layer rule (F28/F29)" in `README.md` Item 6]**
   - `F29` compared two competing two-layer rules (Rule A: first two nonzero shells with half-shift on equal signs; Rule B: first nonzero shell and first opposite-sign shell). `h123.py` and `H123.md` unambiguously define and test **Rule A**; `README.md` refers generically to *"The two-layer rule (F28/F29)"* without noting that on `kagome q = 0` Rule A fails (shells `1, 3`) whereas Rule B would pick shells `1, 4` and agree.

---

## Summary of Commands Run and Output Files

All commands were executed sequentially (`ONE job at a time`, each `< 2.5 min`) under `taskset -c 2,3 nice -n 19`:

1. **Step 1 (Replay & diff)**:
   - Command: `taskset -c 2,3 nice -n 19 bash experiments/XCHECK_ramanujan_round10/run_all.sh` (preceded by snapshotting `outputs/` & `TABLE.md` and followed by `git diff` and `git checkout --` restoration of tracked files).
   - Output files: `verification_agy/step1_git_head.txt`, `verification_agy/step1_git_status_before.txt`, `verification_agy/step1_replay_summary.txt`, `verification_agy/step1_replay_diff.patch`, `verification_agy/committed_snapshot/`, `verification_agy/replayed_snapshot/`.
2. **Step 2 (Hashes & wording check)**:
   - Command: `taskset -c 2,3 nice -n 19 bash -c 'cd experiments/XCHECK_ramanujan_round10 && sha256sum -c SOURCE_SHA256.txt'` + Python verification of `SHA256SUMS` and `hypotheses/frozen_sha256.tsv`.
   - Documented in Section 2 above (`8/8`, `29/29`, and `5/5` hashes `OK`).
3. **Step 3 (Independent 256-bit Arb enumeration & partial sums)**:
   - Command: `taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -u experiments/XCHECK_ramanujan_round10/verification_agy/step3_recompute.py | tee experiments/XCHECK_ramanujan_round10/verification_agy/step3_output.txt`
   - Output files: `verification_agy/step3_output.txt`, `verification_agy/step3_results.json`.
4. **Step 4 (Numerical & Arb tail-bound audit)**:
   - Command: `taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -u experiments/XCHECK_ramanujan_round10/verification_agy/step4_tail_check.py | tee experiments/XCHECK_ramanujan_round10/verification_agy/step4_output.txt`
   - Output files: `verification_agy/step4_output.txt`, `verification_agy/step4_results.json`.
5. **Step 5 (Mutation tests on copied scripts)**:
   - Command: `taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -u experiments/XCHECK_ramanujan_round10/verification_agy/step5_mutants.py | tee experiments/XCHECK_ramanujan_round10/verification_agy/step5_output.txt`
   - Output files: `verification_agy/mutants/m{1,2,3,4}_*.py`, `verification_agy/step5_output.txt`, `verification_agy/step5_results.json`.
6. **Step 6 (Independent perovskite & 3 solvable sums check)**:
   - Command: `taskset -c 2,3 nice -n 19 /mnt/data/xdev-cache/venv-arb/bin/python3 -u experiments/XCHECK_ramanujan_round10/verification_agy/step6_h115_h123.py | tee experiments/XCHECK_ramanujan_round10/verification_agy/step6_output.txt`
   - Output files: `verification_agy/step6_output.txt`, `verification_agy/step6_results.json`.

---

## Not Verified

- **Lean formalization**: Not compiled or inspected (`lake build` prohibited by task rules; `XCHECK_ramanujan_round10` contains no Lean files).
- **Deligne's Ramanujan-conjecture bound $|\tau(m)| \le d(m) m^{11/2}$**: Treated as a cited theorem from the published literature (only the elementary step $d(m) \le 2\sqrt{m}$ and $\zeta(11) < 1.0005$ were verified analytically and in Arb for `m > 4,000` and `m > 10,000`).
- **Remaining 8 of 11 rows of `h123.py`**: Replayed via `run_all.sh` up to `n <= 4,096` and checked at the two-layer set logic level (`rule_set` vs `n_set`), but not independently re-enumerated in `step6_h115_h123.py` (which re-enumerated the 3 requested rows: `kagome q = 0`, `uncharged D4`, and `CuO2 from Cu` for `n <= 200`).
- **All-`n` machine proofs of `h115.py` and `h123.py` identities**: `h115.py` was independently enumerated for `n <= 400` (and checked by parity-class algebra in Section 3/6); `h123.py`'s three rows were independently enumerated for `n <= 200`.
- **External round-10 repository history**: `hypotheses/frozen_sha256.tsv` and `SOURCE_SHA256.txt` were verified against the files in this worktree, but the external round-10 repository (`H110`, `H111`, `H114`, git timestamps prior to copying) is outside this worktree and could not be inspected.
- **Zeros of any Dirichlet series to the left of the dominance thresholds**: As `README.md` notes, `S(sigma) > 1` only proves failure of the first-shell triangle-inequality method at `sigma`, not the existence or location of zeros.
