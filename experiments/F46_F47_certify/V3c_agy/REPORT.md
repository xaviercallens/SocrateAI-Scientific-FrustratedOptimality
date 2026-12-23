# Cross-Model Independent Verification Report — Cuprite `[2.0975, 2.1025]` (Addendum 2) & F45 Tail-Assembly Control

- **Verifier:** Antigravity / Gemini Carbon (High) — distinct model family from the producer (Claude).
- **Posture:** Adversarial cross-family verification (*try to refute, not to confirm*).
- **Worktree & Commit Audited:** `CHECKOUT`, detached `HEAD` at `agora/claude/v3-followup` (`970c206c61fc1d2a6ca951a79e36fc8e83c17f59`).
- **Date (UTC):** `2026-12-23` (`18:56:08Z` – `19:35:00Z`).
- **Toolchain & Execution Policy:** `rustc 1.97.1`, `cargo 1.97.1`, `Python 3.12` + `python-flint 0.9.0` (`PYTHON_ARB -I`). Strictly **one heavy job at a time**, pinned to cores `4,5` (`taskset -c 4,5 nice -n 19`). Zero tracked files modified; zero commits, pushes, PRs, or external actions; all >200 MB certificate files deleted after hashing and verification. **No tier promoted.**

---

## Verdict Table

| # | Component / Claim Audited | Verdict | Key Quantitative Result | Wall Time | Raw Log / Script in `OUT` |
|---:|---|---|---|---:|---|
| 1 | `rust/` diff vs `origin/main` & `frustopt` build/tests | **CONFIRMED (with ref note)** | `origin/main` (`53e633a`) already merges PR #37 (`diff = 0` lines); vs pre-merge parent `5ce3629`, commit `17d1cd0` changes **only a 5-line `//` test comment** in `cert_check_g.rs` (lines 2429–2436). `24/24` lib + `12/12` `cert_check_g` unit tests pass. | `43 s` | `01_build_and_diff.log` |
| 2a | Replay `torus_g cuprite 13 20000 2.10 2.10 0.1 20000000 0.00741 ... smooth o2` + SHA-256 | **CONFIRMED (byte-for-byte)** | `CERT_NO_ZERO(f64)`, `nodes=7147883`, `open=0`, `centre=0.1757`, `slack=0.1692`, `vol=1.000000`; 202 MB JSON SHA-256 **`9d3383165566afa0ec56e104d1fe25fa350ef8c465a6c8c6c47413f6685d914b`** (64/64 hex match). | `1003.7 s` (`16m 44s`) | `02_torus_g_search.log`, `cert_cuprite_2.1000.sha256` |
| 2b | Replay `cert_check_g cuprite <cert> 2.0975 2.1025` | **CONFIRMED (number-for-number)** | `PI, C0, C1, C2` pass; `terms=339`, `leaves=3573942` (`1st=285652`, `2nd=3288290`), `slack=[0.1682787 +/- 5.70e-14]`, `worst_lower_bound=[3.9224269e-8 +/- 8.45e-14]`, `certified=True`, **`rc=0`**. | `807.3 s` (`13m 27s`) | `03_cert_check_g.log` |
| 3 | Independent 256-bit Arb recomputation of the 3 slack terms & `pad = 0.00741` | **CONFIRMED** | Spatial == Jacobi-theta $a(n)$ for all $n \le 20000$. `slack(2.0975, 2.1025) = 0.168278680781942027`; $\Delta\text{slack} = E + \Delta\text{NS} + \Delta\text{tail} = 0.006485488171827950 < \text{pad} = 0.00741$ (`+14.26%` safety margin, `+0.0009245`). | `3 s` | `recompute_slack_arb.py`, `05_recompute_slack_arb.log` |
| 4a | Negative control 1 — strips the certificate must **not** certify | **PASS (properly rejected)** | Lower strip `[1.9975, 2.0025]` rejected (`worst = -0.21704424`, **`rc=1`**); over-wide strip `[2.0950, 2.1050]` (`w=0.010 >` pad budget) rejected on 5th leaf (`worst = -0.003489378`, **`rc=1`**). | `19.6 s` | `04_negative_controls.log` |
| 4b | Negative control 2 — deleted leaf (`drop_leaf` & physical JSON deletion in `Mode::Normal`) | **PASS (properly rejected)** | `drop_leaf` on 3,573,942-leaf cert fails `C1` (`leaves=3573941`, `kraft_eq_one=false`, `exact_partition=false`, **`rc=2`**); physical removal of middle leaf from JSON on disk in `Mode::Normal` fails `C1_complete_tree` (**`rc=2`**). | `24 s` | `04_negative_controls.log`, `04b_deleted_leaf_normal_mode.log` |
| 5a | F45 `test_tail_assembly.py` & `... mutants`: validity of `/10` reasoning | **PARTIALLY CONFIRMED (2 caveats + 1 docstring refutation)** | `/10` is genuinely valid on `lam_coeffs` (`t1` has $\ge 47.7\times$ slack on test points and $245\times$ on F45 window due to $v^{1/2-\sigma} \le 1$), **but**: (i) standalone `t2` only has slack **`1.050`** (CsCl) / **`1.075`** (ZnS), surviving `/10` solely because `floor_tc` suppresses `t2` to $10^{-127} \ll t_1 \sim 10^{-52}$; (ii) docstring claim *"caught exactly when $K > \text{slack}$"* is **refuted** for $K \in (47.70, 58.25]$ (`K=48,50,52,55` all give `caught=False` due to $\ell_2$ vs $\ell_\infty$ `acb` mismatch). | `51 s` | `06_f45_tail_assembly.log`, `06b_l2_vs_linf_slack.log` |
| 5b | Would `test_tail_assembly.py` miss a real fault? | **YES — FAULTS DEMONSTRATED** | Four concrete in-memory mutants pass `test_tail_assembly.py` (`exit 0`, 24/24 overlaps) while breaking soundness in `f45b_fine.py`: extra `/fac` (`JMAX=3` misses $j=24$ error of $10^{21}\times$), `log(Tc1)` vs `log(4*Tc1)` (unsound at $j=24$), `Tc2=8` + `t2=0` (self-comparison cancels $10^{-32}$ error, unsound by $10^{20}\times$), and `tail = t1` (drops `t2` completely). | `34 s` | `audit_tail_assembly.py`, `06_f45_tail_assembly.log` |

---

## 1. Task 1 — Git Diff Audit and `rust/frustopt` Build

1. **Branch and `origin/main` status (`01_build_and_diff.log`):**
   - `HEAD` (`agora/claude/v3-followup`): `970c206c61fc1d2a6ca951a79e36fc8e83c17f59`.
   - `origin/main`: `53e633a822d51f7ed48e8887d59e9f9a5846d46a` (`Merge pull request #37 from xaviercallens/agora/claude/v3-followup`, merging `970c206` into `5ce3629d32f10ae501061ade5c16c6f29441d53f`).
   - Because PR #37 was already merged into `origin/main` before this verification session ran, `git diff origin/main -- rust/` returns **0 lines**.
   - Comparing against the pre-merge `origin/main` parent `5ce3629` (`git diff 5ce3629..HEAD -- rust/`, commit `17d1cd053d118fa6c79f34ed63b885b36b2e1522`) confirms **100%** that the sole change under `rust/` is in `rust/frustopt/src/bin/cert_check_g.rs` lines 2429–2436 (inside `#[test] fn tails_exceed_direct_sums_and_c2_lower_bounds`), replacing a 4-line `//` comment with an updated 5-line `//` comment documenting the decoupled `c2_qmax` guard. Zero executable Rust statements were altered. (Note: the local ref `main` sits at an older pre-F44 ancestor `b0a5baaf`.)
2. **Build & Unit Tests:**
   - `cargo build --release --locked --bin torus_g --bin cert_check_g` succeeded cleanly (`rustc 1.97.1`).
   - `cargo test --release --locked` passed all **24/24** `frustopt` library tests and all **12/12** `cert_check_g` unit tests (`0` failures). `git status --short` remained empty throughout.

---

## 2. Task 2 — Full Replay of Cuprite `[2.0975, 2.1025]` (`width = 0.005`, `pad = 0.00741`)

Every single number printed by `torus_g`, `sha256sum`, and `cert_check_g` matches `experiments/F46_F47_certify/cuprite_210_width005_output.txt` and `experiments/F46_F47_certify/RESULT.md` (Addendum 2) identically:

| Quantity | Producer (`cuprite_210_width005_output.txt`) | Independent Verifier (`02_torus_g_search.log`, `03_cert_check_g.log`) | Match |
|---|---|---|---|
| `torus_g` verdict & $\sigma$ | `cuprite sigma=2.1000 CERT_NO_ZERO(f64)` | `cuprite sigma=2.1000 CERT_NO_ZERO(f64)` | **EXACT** |
| Search `nodes` / `open` | `7147883` / `0` | `7147883` / `0` | **EXACT** |
| `min\|Ztrunc\| centre` / `slack` | `0.1757` / `0.1692` | `0.1757` / `0.1692` | **EXACT** |
| `certified_volume` | `1.000000` | `1.000000` | **EXACT** |
| Certificate file size | *(uncommitted, >200 MB)* | `202 MiB` (deleted after checks) | — |
| Certificate SHA-256 | `9d3383165566afa0ec56e104d1fe25fa350ef8c465a6c8c6c47413f6685d914b` | `9d3383165566afa0ec56e104d1fe25fa350ef8c465a6c8c6c47413f6685d914b` | **EXACT (64/64)** |
| Control `PI` | `pass [3.141592653589793 +/- 4.44e-16]` | `pass [3.141592653589793 +/- 4.44e-16]` | **EXACT** |
| Control `C0_cert_header` | `pass {'M': 13, 'N': 20000, 'material': 'cuprite'}` | `pass {'M': 13, 'N': 20000, 'material': 'cuprite'}` | **EXACT** |
| Control `C1_complete_tree` | `pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 3573942, 'exact_partition': true}` | `pass {'kraft_eq_one': true, 'prefix_free': true, 'leaves': 3573942, 'exact_partition': true}` | **EXACT** |
| Control `C2` (`tail_2.2` / `lower_2.2`) | `[0.018149445 +/- 6.25e-16]` / `[0.017331438 +/- 1.09e-14]` | `[0.018149445 +/- 6.25e-16]` / `[0.017331438 +/- 1.09e-14]` | **EXACT** |
| Control `C2` (`tail_s1` / `lower_s1`) | `[0.058530914 +/- 1.87e-15]` / `[0.056067785 +/- 3.33e-14]` | `[0.058530914 +/- 1.87e-15]` / `[0.056067785 +/- 3.33e-14]` | **EXACT** |
| Active 13-smooth `terms` | `339` | `339` | **EXACT** |
| Checker `slack` | `[0.1682787 +/- 5.70e-14]` | `[0.1682787 +/- 5.70e-14]` | **EXACT** |
| `leaves` (`first_order` / `second_order`) | `3573942` (`285652` / `3288290`) | `3573942` (`285652` / `3288290`) | **EXACT** |
| `worst_lower_bound` | `[3.9224269e-8 +/- 8.45e-14]` | `[3.9224269e-8 +/- 8.45e-14]` | **EXACT** |
| `certified` / `STRIP_CERTIFIED` / `rc` | `True` / `pass` / `0` | `True` / `pass` / `0` | **EXACT** |

*(Wording check on `RESULT.md` Addendum 2: every number quoted in prose — strip `[2.0975, 2.1025]`, pad `0.00741`, `7 147 883` nodes, `9d338316…914b`, `3 573 942` leaves, slack `0.1682787`, worst lower bound `3.92·10⁻⁸`, `rc 0` — accurately reflects `cuprite_210_width005_output.txt`. Note also the binary-tree identity $2 \times 3\,573\,942 - 1 = 7\,147\,883$.)*

---

## 3. Task 3 — Independent 256-bit Arb Recomputation of the Three Slack Terms and Pad Check

Using `recompute_slack_arb.py` (`python-flint 0.9.0`, 256-bit `arb` precision, zero Rust code shared):

1. **Dual independent verification of $a_{\text{cuprite}}(n)$ for all $1 \le n \le 20000$:**
   - Spatial $(\mathbb{Z}/4\mathbb{Z})^3$ enumeration ($\text{O}$ at $(0,0,0), (2,2,2) \bmod 4$ with weight $+2$; $\text{Cu}$ at $(1,1,1), (3,3,1), (3,1,3), (1,3,3) \bmod 4$ with weight $-1$) matched **identically** at every $1 \le n \le 20000$ against the exact integer Jacobi-theta power series $\Theta_{\text{cuprite}}(q) = 2\big(\theta_3(q^{16})^3 - 1 + \theta_2(q^{16})^3\big) - \frac{1}{2}\theta_2(q^4)^3$.
   - Up to $N = 20000$: **`339`** nonzero 13-smooth shells $\mathcal{S}$ (`(3,-4), (11,-12), (12,16), (16,12), (27,-16), (32,24), ...`) and **`3830`** nonzero non-13-smooth shells $\mathcal{N}$ (`(19,-12), (43,-12), (51,-24), ...`).
2. **Three terms of the checker slack on $[s_1, s_2] = [2.0975, 2.1025]$ ($s_m = 2.10, h_w = 0.0025$):**
   - **Term 1 — Voronoi-cube integral tail bound at $s_1 = 2.0975$:**
     $$\text{tail}(s_1) = 2\left(\frac{\sqrt{N}}{\sqrt{N} - \sqrt{3}/2}\right)^{2s_1} \frac{4\pi (\sqrt{N} - \sqrt{3}/2)^{3 - 2s_1}}{2s_1 - 3} = \mathbf{0.0585309140384598961} \pm 1.00\times 10^{-20}.$$
     *(Strictly exceeds C2 majorant lower bound $0.0560677852043163$, and is $\approx 29\times$ larger than the actual partial sum $\sum_{20001 \le n \le 80000} |a(n)| n^{-s_1} = 0.00199338672486907$ because cuprite occupies only $6/64$ sites of $\mathbb{Z}^3$ with mean $|q| = 1/8$ vs $q_{\max} = 2$.)*
   - **Term 2 — Non-13-smooth remainder at $s_1 = 2.0975$:**
     $$\text{NS}(s_1) = \sum_{n \in \mathcal{N}} |a(n)| n^{-s_1} = \mathbf{0.106229603182348438} \pm 5.24\times 10^{-20}.$$
   - **Term 3 — Smooth $\sigma$-variation strip bound on $[2.0975, 2.1025]$:**
     $$E_{\text{MVT}}(s_1, s_2) = h_w \sum_{n \in \mathcal{S},\, n > 1} |a(n)| (\log n) n^{-s_1} = \mathbf{0.00351816356113369238} \pm 3.95\times 10^{-21}.$$
     *(Strictly dominates the exact convex MVT supremum $\sum_{n \in \mathcal{S}} |a(n)|(n^{-s_1} - n^{-s_m}) = 0.00350639778329896189$.)*
   - **Sum (total checker slack):**
     $$\text{slack}_{\text{check}}(2.0975, 2.1025) = \mathbf{0.168278680781942027} \pm 4.62\times 10^{-19},$$
     confirming `cert_check_g`'s printed 7-digit interval `[0.1682787 +/- 5.70e-14]` (and `C6`'s `E = [0.00351816 +/- 1.99e-16]`).
3. **Check of `pad = 0.00741` against the three centre-to-left-edge shift terms ($\Delta\text{slack}$, as in V3):**
   - At $s_m = 2.10$: $\text{tail}(2.10) = 0.0568651340506432086$, $\text{NS}(2.10) = 0.104928058559470868$, unpadded search baseline $\text{slack}_0(2.10) = 0.161793192610114077$.
   - Shifting from $s_m = 2.10$ to $[2.0975, 2.1025]$ adds:
     - $E(2.0975, 2.1025) = \mathbf{0.00351816356113369238}$ (`54.25%` of $\Delta\text{slack}$)
     - $\Delta\text{NS} = \text{NS}(2.0975) - \text{NS}(2.10) = \mathbf{0.00130154462287756993}$ (`20.07%` of $\Delta\text{slack}$)
     - $\Delta\text{tail} = \text{tail}(2.0975) - \text{tail}(2.10) = \mathbf{0.00166577998781668747}$ (`25.68%` of $\Delta\text{slack}$)
     - **Total $\Delta\text{slack} = \mathbf{0.00648548817182794977} \pm 3.04\times 10^{-21}$.**
   - With `pad = 0.00741`:
     - $\text{pad} - \Delta\text{slack} = \mathbf{+0.00092451182817205023} > 0$ (`pad / Δslack = 1.142550846`, i.e., **`+14.26%` excess cover**).
     - Including `torus_g`'s `+10^{-7}`, $\text{slack}_{\text{search}} = 0.1692032926 > \text{slack}_{\text{check}} = 0.1682786808$ while remaining well below $\min |Z_{\mathcal{S}}(2.10; \text{centre})| = 0.1757$.

---

## 4. Task 4 — Negative Controls on the Certificate (`04_negative_controls.log`, `04b_deleted_leaf_normal_mode.log`)

1. **Strips the certificate must NOT certify (both rejected with `rc = 1`):**
   - **Lower strip `[1.9975, 2.0025]`:** `PI, C0, C1, C2` pass; `slack = [0.3701090 +/- 1.14e-13]`; fails immediately on leaf 0 (`first_order=0, second_order=0, certified=False, worst_lower_bound=[-0.21704424 +/- 1.58e-13]`, `control STRIP_CERTIFIED: FAIL`, **`rc = 1`**).
   - **Over-wide strip `[2.0950, 2.1050]` (centred at `2.10`, width `0.010`, where $\Delta\text{slack} \approx 0.01309 > \text{pad} = 0.00741$):** `PI, C0, C1, C2` pass; `slack = [0.1748795 +/- 5.75e-14]`; fails on the 5th leaf (`first_order=1, second_order=3, certified=False, worst_lower_bound=[-0.0034893780 +/- 9.91e-14]`, `control STRIP_CERTIFIED: FAIL`, **`rc = 1`**).
2. **Deleted leaf (both rejected at `C1` with `rc = 2`):**
   - **Built-in `drop_leaf` mode on the full 3,573,942-leaf `2.10` certificate:** `control C1_complete_tree_drop_leaf: FAIL {'kraft_eq_one': false, 'prefix_free': true, 'leaves': 3573941, 'exact_partition': false}`, `NO VERDICT: control failure in C1_complete_tree_drop_leaf`, **`rc = 2`**.
   - **Physical JSON mutation tested in `Mode::Normal` (without any test flag):***(Disclosure: our first inline one-liner `[4B-1]` in `04_negative_controls.log` had an escaped-quote syntax error before deleting `cup210w/`; we therefore ran a clean physical JSON leaf-deletion test `[4B-1b]` in `04b_deleted_leaf_normal_mode.log` on a fresh `cert_cuprite_2.1500.json` of `111,024` leaves, deleting middle leaf index `55512` of depth `17` on disk and invoking `cert_check_g` in normal 4-argument mode.)* Unmodified cert passed (`rc = 0`); the 1-leaf-deleted JSON file failed `control C1_complete_tree: FAIL {'kraft_eq_one': false, 'prefix_free': true, 'leaves': 111023, 'exact_partition': false}` with `NO VERDICT: control failure in C1_complete_tree`, **`rc = 2`**, and all temporary JSON files were removed.
3. **Additional soundness check (`--sound` on the full `2.10` certificate):** `C5_bounds_below_point_values: pass {'boxes': 70, 'violations': 0}` and `C6_strip_term_bounds_sigma_variation: pass {'points': 40, 'violations': 0, 'E': '[0.00351816 +/- 1.99e-16]', 'slack_decomposition': true}`, `rc = 0`.

---

## 5. Task 5 — Audit of `experiments/F45_alignement_cscl_zns/B/test_tail_assembly.py`

Replayed with `PYTHON_ARB -I` (`06_f45_tail_assembly.log`):
- `test_tail_assembly.py` → `all pairs of balls overlap = True; smallest slack of the tail bound = 47.7`, `control tail_assembly: pass`, **`rc = 0`**.
- `test_tail_assembly.py mutants` → `/10` (`caught = False`), `/100, /1000, /10000, /1000000` (`caught = True`), `MUTANT TABLE AS EXPECTED`, **`rc = 0`**.

### 5.1 Is its reasoning ("the tail bound exceeds the true tail by a factor >= 47.7, so dividing by 10 is still valid") correct?

**The explanation of why `(t1 + t2) / 10` remains a valid enclosure is mathematically CORRECT, subject to two caveats and one factual refutation of the docstring's threshold rule:**

1. **Why `/10` genuinely remains valid for `lam_coeffs` (`audit_tail_assembly.py` §B):**
   In `TAIL_BOUNDS.md` §2, `t1` bounds $|(4v)^{-c} v^{1/2}| = 4^{-\sigma} v^{1/2-\sigma}$ uniformly by $1/8$ (as if $v = 1$), throwing away the decay factor $v^{1/2-\sigma} \le T_{c1}^{1/2-\sigma}$ on $[T_{c1}, \infty)$. At `TMAX_SMALL = 1.0`, `lam_coeffs` sets $T_{c1} = 38$ (CsCl) and $T_{c1} = 50$ (ZnS), yielding a true $\ell_2$ conservative factor of $47.695$ at `("cscl", 1.51+3i, j=0)` (combining $38.3^{1.01} \times \frac{14.2}{12} \times 4^{0.01}$). Across all $t_{\max} \ge 0$ and $\sigma > 1.5$, the infimum (at $\sigma \to 1.5^+, \tau = 0, t_{\max} = 0 \implies T_{c1} = 37$) is **`44.18 > 10`** (and even at negative $t_{\max} \le -44$ hitting the `Tc1 = 8` floor, the ratio at `1.5001+0i` is **`14.57 > 10`**; on F45's actual window $t_{\max} \ge 200, \sigma \ge 1.55$, the slack is **`245.4`**). Thus `(t1 + t2) / 10` really does enclose the true tail, which explains why neither `selftest` nor a two-cutoff overlap test rejects `/10`.
2. **Caveat 1 — The second tail bound `t2` does NOT have slack $\ge 47.7$ (`audit_tail_assembly.py` §A):**
   Unlike `t1`, `t2` keeps the power $T_{c2}^{e_2}$ ($e_2 = \sigma - 1$). Direct Arb evaluation at `c = 1.51 + 0i, Tc2 = 10, j = 0` shows that `t2` exceeds $|\text{true\_tail}_2|$ by only **`1.05006×`** for CsCl ($C_2 / 8 = 8.4 / 8$) and **`1.07506×`** for ZnS ($C_2 / 4 = 4.3 / 4$). Dividing `t2` alone by $10$ underestimates the second tail by $\sim 9.5\times$. The edit `(t1 + t2) / 10` stays valid **only** because `lam_coeffs` applies `floor_tc = ceil(tmax/2 + 30)` to `Tc2` as well (`Tc2 = 31` at `tmax = 1`), making $t_2 \sim e^{-93\pi} \approx 10^{-127}$ roughly $75$ orders of magnitude smaller than $t_1 \sim 10^{-52}$.
3. **Refutation of the docstring's exact-threshold statement (`06b_l2_vs_linf_slack.log`):**
   Lines 11 & 17 of `test_tail_assembly.py` state: *"An edit that divides the tail by K is caught exactly when K > slack"* (`slack = 47.695`). **This is false for $K \in (47.70, 58.25]$:** `survey()` computes `slack = rad / d` using the **Euclidean $\ell_2$ norm** $d = \|\Delta\|_2$, whereas `acb(sym(tail), sym(tail))` is an **axis-aligned $\ell_\infty$ square** $[-\text{rad}, \text{rad}]^2$ tested by `acb.overlaps` ($\|\Delta\|_\infty = \max(|\Delta_{\text{re}}|, |\Delta_{\text{im}}|) \le \text{rad}$). Because the complex phase of $\Delta$ at `cscl 1.51+3i` is oblique, the actual overlap threshold on the 6 test points is **`58.255`**, not `47.695`. Direct test: $K \in \{48, 50, 52, 55\}$ all satisfy $K > 47.695$ (violating the $\ell_2$ tail bound!), yet all return **`caught = False`**. `test_tail_assembly.py mutants` passed only because its coarse grid `(10, 100, 1000, ...)` stepped completely over $(47.70, 58.25]$.

### 5.2 Would `test_tail_assembly.py` miss a real fault? — **YES (4 concrete unsound/assembly mutants proved by computation)**

In `audit_tail_assembly.py` §C (`06_f45_tail_assembly.log`), we constructed four realistic code faults in `f45b_fine.py` (in memory, without touching disk) that **all pass `test_tail_assembly.py` (`exit 0`, 24/24 ball overlaps)** while breaking soundness:

| Mutant | Simulated Fault in `f45b_fine.py` (`lam_coeffs`) | `test_tail_assembly.py` Result | Why It Is a Real Soundness Fault in `f45b_fine.py` |
|---|---|---|---|
| **M1** | Grouping `tail` inside `/ fac`: `(I1 + I2 + acb(sym(tail), sym(tail))) / fac` (dividing by $j!$ twice) | **PASS (`exit 0`)**, min slack `7.95` | `test_tail_assembly.py` tests only `JMAX = 3` ($j! \le 6 < 58.25$), whereas `f45b_fine.py` uses **`J = 24`**. At $j = 24, c = 1.55 + 200i$, M1 gives `rad = 2.79e-216` vs true tail `7.04e-195` (**disjoint balls; under-enclosed by $2.5 \times 10^{21}\times$**). |
| **M2** | Omitting `4 *` in `L4`: `L4 = arb(Tc1).log()` instead of `(arb(4) * Tc1).log()` | **PASS (`exit 0`)**, min slack `18.14` | At $j \le 3$, $(\frac{\log 152}{\log 38})^3 = 2.63 < 58.25$; at **`j = 24`** on F45's window (`c = 1.55 + 200i, tmax = 200`), M2 gives `rad = 4.49e-195 < |true_err| = 7.04e-195` (**disjoint balls, unsound**; at `1.51 + 0i`, unsound by $47.9\times$). |
| **M3** | Freezing `Tc2 = 8` (ignoring `tmax`) + dropping `t2` (`tail = t1`) | **PASS (`exit 0`)**, min slack `47.69` | Two-cutoff self-comparison (`lam_coeffs(1.0)` vs `lam_coeffs(80.0)`) is **blind to any `tmax`-independent error**: the missing `[8, \infty)` integral of $G_2$ cancels identically on both sides! At `c = 2 + 0.5i`, M3 returns `rad = 8.05e-53` while missing true $\Lambda_{\text{cscl}}(c)$ by `1.24e-32` (**unsound by $1.5 \times 10^{20}\times$**). |
| **M4** | Dropping the second tail completely (`tail = t1`) | **PASS (`exit 0`)**, min slack `47.69` | `t2` ($\sim 10^{-127}$) is completely unresolved at `TMAX_SMALL = 1.0, PREC = 500` (drowned by `t1 ~ 10^{-52}` and smaller than `tol = 2^{-420} = 3.74e-127`). |

*(Remedies if the producer hardens this control later: test up to `JMAX = J = 24` including `j = 24`; use $\|\Delta\|_\infty$ or assert containment against an independent high-$\sigma$ Dirichlet-series derivative $\sum_{n \le N} (-\log n)^j a_X(n) n^{-c}$ for $j = 0..24$; and test `I2 + t2` in isolation by varying `Tc2` independently of `Tc1`.)*

---

## 6. Task 6 — What Is NOT Verified

1. **Isolated strip, not a half-plane:** Only the vertical strip $\sigma \in [2.0975, 2.1025]$ (width $0.005$) is certified zero-free for `cuprite`. No contiguous ladder of certified strips bridges $[2.1025, 2.1536]$ up to a proved dominance threshold, nor is anything below $\sigma = 2.0975$ certified.
2. **Oxygen-origin series only (`cuprite` = Wyckoff $2a$ O-site potential):** In `Cu₂O` ($Pn\bar{3}m$), oxygen ($2a$) and copper ($4b$) occupy inequivalent Wyckoff positions. `cuprite` in `torus_g` and `cert_check_g` certifies only the O-origin series $Z_{\text{cuprite, O}}(s)$ (weights $\text{O}: +2, \text{Cu}: -1$). Unlike cubic perovskite (where origins A, B, and O are each certified separately), neither the Cu-origin series $Z_{\text{cuprite, Cu}}(s)$ nor the total unit-cell Madelung Epstein combination is certified here.
3. **Other F46/F47 strips and `certify_with_measured_pad.sh` outputs not re-run in this session:** Aside from `cuprite [2.0975, 2.1025]` (`pad = 0.00741`) and the auxiliary `cuprite [2.1475, 2.1525]` (`pad = 0.00575`) used in Task 4b, the other six structures of `experiments/F46_F47_certify/RESULT.md` and `measured_pad_output.txt` were not replayed in this run.
4. **Leaf-evaluation trust base is custom IEEE-754 `f64` interval arithmetic (`Iv`), not Arb or Lean 4:** While all $20\,000$ cuprite coefficients, C2 bounds, and the 3 strip-slack terms were independently verified in 256-bit Arb (`python-flint`), the **3,573,942 torus-leaf evaluations** (`worst_lower_bound = +3.9224269e-8`) rely on `cert_check_g`'s `f64` outward-rounded interval implementation (`frustopt::interval::Iv`, Higham error bounds `5.0e-15` in `cos_sin_small` and `5.5e-15` in `exp_fast`, and Rust non-contracted IEEE-754 arithmetic). They were not re-evaluated leaf-by-leaf in Arb, nor formally verified in Lean 4 (Tier A).
5. **Analytic reduction from Bohr-torus positivity to vertical-strip zero-freeness is unformalized:** The Kronecker/Bohr-torus lifting inequality, the MVT strip bound $E$, and the Voronoi-cube spherical tail bound are checked analytically on paper and numerically via `C2`/`C5`/`C6`, not proved in Lean 4.
6. **F45 Stage B fine-piece full 78.2-core-hour run (`f45b_fine.py` / `out_fine/f45b_results.json`) is NOT verified here:** Task 5 audited `test_tail_assembly.py` and `lam_coeffs` tail assembly only; we did not replay the 944-element winding-number shards, did not audit the Cauchy majorant $M$ or argument-principle piece gluing across `out_fine/`, and `acb.integral` / `acb.modular_theta` remain in the unverified library trust base.
7. **No epistemic tier promotion:** Per `AGENTS.md` Rule 3, no tier is set or promoted by this report.
