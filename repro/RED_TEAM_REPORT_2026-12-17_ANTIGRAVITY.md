# Independent Second Certification & Red-Team Report (Antigravity / Gemini)

- **Verifier / tool:** Google Antigravity (Gemini; independent external model family — wrote nothing in this repository prior to this audit)
- **Date:** 2026-12-17
- **Repository:** `xaviercallens/SocrateAI-Scientific-FrustratedOptimality`
- **Commit audited:** `1da478399dc33b1307443dff2da72a55cb8c8344` (`git log -1 --format=%H -- SHA256SUMS` = `1da478399dc33b1307443dff2da72a55cb8c8344`, executed in a fresh clone outside the repository)
- **Machine:** Ubuntu 24.04.5 LTS, Linux `6.18.65` x86_64, 4× Intel Xeon @ 2.30 GHz, 15 GiB RAM + 8 GiB swap
- **Toolchains:** Python `3.12.16` (`python-flint 0.9.0`, `mpmath 1.4.1` via `repro/requirements.lock --require-hashes`), `rustc 1.100.0 (0ef1bc386 2026-11-09)`, `cargo 1.100.0 (3acc79c0c 2026-11-05)`, `elan 4.5.0 (36ddaff58 2026-11-30)`, `Lean 4.34.0-rc2 (commit 6a10ac8c22beadecabdbb0919c2b50214762f91d, Release)`
- **Scope:** Full protocol of `repro/RED_TEAM.md` (**all Levels 0, 1, 2, and full Level 3 — 39/39 Lean modules** + Attacks 1–6) **and** independent reproduction/audit of the frustrated optimization proofs (`rust/frustopt`, `experiments/F8_decisive/A2_phi3/cert2.py`, Section 4 hand proofs).
- **Epistemic note:** No tier is promoted by this report (`AGENTS.md` Rule 3). This is a second independent verification on a second machine and second model family (invoked by the repository owner), not yet an independent external human reproduction.

---

## Executive Verdict

| Core Claim | Verdict | Summary |
|---|---|---|
| **Lean 4 certification of Leech (Full Level 3: M1–M4, frozen F1, and all 51 zeros M3′)** | **REPRODUCED & SOUND** (minor prose nit on `boxes_sepQ`) | **All 39/39 modules** (12 Level 2 + 27 M3′) recompiled cleanly from scratch on a second machine (`4,806 s` build, `4,726 s` `leanchecker`, `2h 38m 52s` combined), **17/17 audited theorems** (`Axioms.lean` 13/13 + `AxiomsM3p.lean` 4/4) use only `[Classical.choice, Quot.sound, propext]`, **39/39 replayed by `leanchecker`**, and **39/39 `.olean` hashes match `repro/OLEAN_SHA256SUMS` bit-for-bit**. Zero `sorry`/`axiom`/`native_decide`/`unsafe` in any Leech file. |
| **First proof of frustrated optimization ($\Phi_3 > 3\times 10^{-4}$ + hand theory + $f_{16}$ m.c.c. ground state)** | **REPRODUCED & SOUND** (conditional on cited Tier L domain lemmas) | Section 4 hand proofs (`lem:reflection`, `lem:attain`, `thm:obstruction`, `cor:dims`) and Loewner covariance lemma verified. Global Rust certificate $\Phi_3 > 3\times 10^{-4}$ reproduced in 183.7 s with **exact box counts** (`1,784,073` evaluated, `495,115` closed, `396,922` infeasible, `2^35/2^35` exact cover); $f_{16}$ m.c.c. unique ground state reproduced in 27.9 s (`280,743` evaluated, `2^80/2^80` exact cover). Independent Arb audits of 200 closed boxes each + 100,000 interval enclosures + negative/fault controls: **0 violations**. |
| **Verification harness & published documentation (`repro/`, `certify_1000.py`, `REPRODUCE.md`, `README.md`, `paper/`)** | **4 CONCRETE DEFECTS + 5 WEAKNESSES FOUND** | Round-up bug makes the Arb square claim `Re s > 12.6864` **false** (`12.68635075... < 12.6864`); `repro/numeric.py` passes **4 simultaneous planted falsifications**; `repro/lean.sh` passes an unreferenced `axiom` + `sorry` planted in `LeechZeros.lean`; `.github/workflows/lean.yml` documented in `REPRODUCE.md` **does not exist**. |

---

## 1. Reproduction Results (`REPRODUCE.md` + Frustrated Optimization)

### Level 0 — Integrity
- **Commands:**
  ```bash
  sha256sum -c --quiet SHA256SUMS
  python3 -I repro/sha256.py check
  ```
- **Output:** `SHA256SUMS` exit code `0` (silent); `1505 files listed, 0 difference(s)`.
- **CI cross-check:** `gh run view 50058014004 --repo xaviercallens/SocrateAI-Scientific-FrustratedOptimality` confirms run `50058014004` (`integrity-and-numeric`, 1m17s) succeeded on GitHub Actions.

### Level 1 — Certified Arb Computations (`repro/numeric.py`)
- **Command:** Fresh venv with `pip install --require-hashes -r repro/requirements.lock` (Python `3.12.16`, `python-flint 0.9.0`, `mpmath 1.4.1`), then `python -I repro/numeric.py`.
- **Duration:** 147 s.
- **Output:**
  ```text
  python 3.12.16 | python-flint 0.9.0 | mpmath 1.4.1
  PASS  three zeros, 90 digits, two formulas  [62 s]  zeros_re_gt_12_verified.json identical to the archive
  PASS  three zeros certified (Arb, argument principle)  [3 s]  certificate.json identical to the archive
  PASS  51 zeros certified (Arb, argument principle)  [67 s]  certificate_1000.json identical to the archive
  PASS  no zero for Re s >= 13.412 (Arb)  [1 s]  certificate_dominance.json identical to the archive
  PASS  51 Lean disks, one zero each (Arb, Krawczyk)  [14 s]  expected output: ALL OK 51 / 51
  PASS  hand demonstration, all numbers  [0 s]  expected output: OK
  RESULT: ALL PASS
  ```

### Level 2 — Lean 4 Certification of Leech (`repro/lean.sh`)
- **Command:** `PATH="$HOME/.elan/bin:$PATH" LEAN_NUM_THREADS=1 bash repro/lean.sh` (cold run downloaded Lean `v4.34.0-rc2` + 8,747 Mathlib cache files, built all 12 modules, passed 13/13 axiom checks, and hit a 10-minute runner command timeout after `leanchecker LeechCoeff`; resumed with `SKIP_CACHE=1 LEAN_NUM_THREADS=1 bash repro/lean.sh` to complete all 12 `leanchecker` replays and hash checks).
- **Footprint measured:** Disk `8.0G` (`lean/.lake`) + `3.0G` (`~/.elan`) = `11.0G`; peak RSS during `LeechZeros51_M` = `10.57 GiB` (`lean`) + `0.91 GiB` (`lake`) ≈ `11.5 GiB` (matches `REPRODUCE.md`).
- **Output (final pass):**
  - Build: 12/12 `PASS` (`LeechCoeff` 12s, `LeechTau` 34s, `LeechM2b` 19s, `LeechZeta` 9s, `LeechHecke` 15s, `LeechZeroExist` 11s, `LeechEM` 16s, `LeechEncl` 17s, `LeechZero1` 45s, `LeechM2d` 15s, `LeechM4` 40s, `LeechZeros` 25s).
  - Axioms: `13/13 theorems use only the three standard axioms` (`['Classical.choice', 'Quot.sound', 'propext']`).
  - Kernel replay: 12/12 `PASS leanchecker` (`11s–35s` each).
  - `.olean` hashes: `INFO 12/12 oleans identical bit for bit to the published ones`.
  - Final: `RESULT: ALL PASS`.
- **Default `lake build`:** `Build completed successfully (8778 jobs)` (confirms `LL-15` fix; `LadderE1.lean` has 8 documented `sorry`, `D5D6Uniqueness.lean` has 3 documented `sorry`).

### Level 3 — Full 39-Module Clean Recompilation (`repro/lean.sh m3p` protocol)
- **Protocol:** Wiped `lean/.lake/build` completely in the fresh clone at commit `1da478399dc33b1307443dff2da72a55cb8c8344` (`0 dirty files`, keeping the pinned Mathlib cache), then executed every step of `repro/lean.sh m3p` sequentially with `LEAN_NUM_THREADS=1` (batched to stay under the runner's 10-minute per-command timeout):
  1. `lake build FrustratedOptimality.<m>` for all 39 modules (`LeechCoeff`..`LeechZeros`, `LeechZeroGen`, `LeechZeroGen2`, `LeechTau170`, `LeechZeroGen3`, `LeechZeros51_{A..J,M,Z17,Z30,Z41..Z44,Z46..Z50}`, `LeechZeros51`).
  2. `lake env lean ../repro/Axioms.lean` + `repro/check_axioms.py` (13 theorems) and `lake env lean ../repro/AxiomsM3p.lean` + `repro/check_axioms.py` (4 theorems).
  3. `lake env "$BIN/leanchecker" FrustratedOptimality.<m>` for all 39 modules.
  4. SHA-256 comparison of all 39 `.olean` files against `repro/OLEAN_SHA256SUMS`.
- **Totals measured:**
  - **Build (39/39 PASS):** `4,806 s` (`80.1 min`) — Level 2 (`437 s`: `LeechCoeff` 73s, `LeechTau` 54s, `LeechM2b` 19s, `LeechZeta` 11s, `LeechHecke` 14s, `LeechZeroExist` 11s, `LeechEM` 14s, `LeechEncl` 16s, `LeechZero1` 45s, `LeechM2d` 15s, `LeechM4` 140s, `LeechZeros` 25s); M3′ infra (`388 s`: `LeechZeroGen` 94s, `LeechZeroGen2` 22s, `LeechTau170` 124s, `LeechZeroGen3` 148s); M3′ zeros + `LeechZeros51` (`3,981 s`: `A` 99s, `B` 137s, `C` 126s, `D` 138s, `E` 261s, `F` 108s, `G` 218s, `H` 295s, `I` 235s, `J` 280s, `M` 122s, `Z17` 185s, `Z30` 190s, `Z41` 157s, `Z42` 194s, `Z43` 195s, `Z44` 131s, `Z46` 213s, `Z47` 136s, `Z48` 250s, `Z49` 141s, `Z50` 148s, `LeechZeros51` 22s).
  - **Axioms (17/17 PASS):** `13/13 theorems use only the three standard axioms` (`Axioms.lean`) + `4/4 theorems use only the three standard axioms` (`AxiomsM3p.lean`: `boxes_zero`, `leech_LSeries_zeros_M3p`, `leech_LSeries_zero_F6`, `leech_LSeries_zero_re_gt_F6`).
  - **Kernel replay `leanchecker` (39/39 PASS):** `4,726 s` (`78.8 min`) — Level 2 (`233 s`: 14s–38s each); M3′ infra (`380 s`: `LeechZeroGen` 82s, `LeechZeroGen2` 15s, `LeechTau170` 127s, `LeechZeroGen3` 156s); M3′ zeros + `LeechZeros51` (`4,113 s`: `A` 102s, `B` 139s, `C` 130s, `D` 143s, `E` 263s, `F` 122s, `G` 224s, `H` 301s, `I` 245s, `J` 280s, `M` 135s, `Z17` 184s, `Z30` 204s, `Z41` 164s, `Z42` 193s, `Z43` 207s, `Z44` 139s, `Z46` 228s, `Z47` 141s, `Z48` 259s, `Z49` 142s, `Z50` 146s, `LeechZeros51` 22s).
  - **Combined build + `leanchecker`:** `9,532 s` (`2h 38m 52s`).
  - **`.olean` SHA-256 comparison:** `INFO  39/39 oleans identical bit for bit to the published ones`.
  - **Final:** `RESULT: ALL PASS`.

### Frustrated Optimization Proofs ($\Phi_3 > 3\times 10^{-4}$, $f_{16}$ m.c.c. Ground State, Theory & Controls)
- **Rust crate (`rust/frustopt`):** Builds with zero external dependencies (`cargo build --release` in 7.72 s); `cargo test`: **24/24 passed**.
- **Global proof $\Phi_3 > 3\times 10^{-4}$ (`cert_c phi3 threads=2`):**
  - `RESULT complete=true closed=495115 infeasible=396922 evaluated=1784073 failed=0 open=0 open_vol=0e0 seconds=183.7`
  - Exact cover: `34359738368 / 2^35 = 1`. Box counts match archived `experiments/F11_rust_phase/runs_c/phi3_final.log` **exactly** (`495115`, `396922`, `1784073`).
  - Independent Arb audit (100-bit `python-flint`) of 200 closed boxes: **0 violations** (min observed $F = 8.249147\times 10^{-4} > 3\times 10^{-4}$, all $\ge$ recorded box LB).
  - Negative control on m.c.c. box at $t = 7\times 10^{-4}$: stays open (`complete=false`, `open_vol=0.114`). With planted `fault=2e-4`: closes in 0.5 s (`complete=true`).
- **Python Arb `cert2.py` (`experiments/F8_decisive/A2_phi3/`):**
  - `sha256sum cert2.py` = `df5d4de4918ca93db281423101c39be0abda9784e38268d87a6be15be716cb0a` (matches `CERTIFICATE.md`).
  - Planted-fault control `h2e_ctl_fault_2e-4_t6.9e-4.json`: `complete=True`, `evaluated=2527` (exact match to `CERTIFICATE.md`).
  - Negative control `fix_ctl_neg_6.9e-4.json`: `complete=False`, `open boxes 5758`, `open_vol=4.393e-2` (83.7 s).
- **Global proof $f_{16}$ unique m.c.c. lattice ground state (`cert_c s1 threads=2`):**
  - `RESULT complete=true closed=85816 infeasible=54460 local=96 evaluated=280743 failed=0 open=0 open_vol=0e0 seconds=27.9`
  - Exact cover: `1208925819614629174706176 / 2^80 = 1`. Box counts match archived `s1_main.log` **exactly**.
  - Independent Arb audit of 200 closed boxes: **0 violations** (min $\Phi - \Phi^* = 6.1186\times 10^{-6} > 0$).
- **Rust interval arithmetic (`cert_c ivdump` + constants):** Independent 250–300 bit Arb check verified all `20,000 × 5 = 100,000` enclosures (`exp_point`, `ln_point`, `mul`, `div`, `sqrt`) + `pi`, `ln2`, `LN2_HI`/`LN2_LO`/`LN2_EPS` with **0 violations**.
- **F8 A1 & `rust/leech_scan` controls:** `h1a_bernoulli.py` (`ALL CHECKS: PASS`), `controls_rank24_e8.py` (24 Niemeier lattices + $E_8$, `PASS`), `rust/leech_scan 200` (14 zeros) & `1000` (51 zeros), `frustopt control`/`obstruct`/`dualtoy`/`refine3` all reproduced.

---

## 2. Adversarial Attacks (`repro/RED_TEAM.md`)

### Attack 1 — Statement Fidelity (Do Lean statements match README & paper?)
**Verdict: `faiblesse` (minor statement-vs-prose overstatements; core mathematical theorems are faithful and non-vacuous)**

- **Checked directly in source:** `LeechCoeff.lean`, `LeechTau.lean`, `LeechZeta.lean`, `LeechHecke.lean`, `LeechM2b.lean`, `LeechM2d.lean`, `LeechEncl.lean`, `LeechZeroExist.lean`, `LeechZero1.lean`, `LeechM4.lean`, `LeechZeros.lean`, `LeechZeroGen.lean`, `LeechZeros51.lean`, `LeechZeros51_A.lean`, `LeechZeros51_M.lean`, `D5D6Uniqueness.lean`, `LadderE1.lean`, `lean-m5/LeechM5/{Bridge,BridgeZero}.lean`, `lean-m5/verify/Ground.lean`.
- **Forbidden token scan:** `rg -n '\b(sorry|admit|axiom|native_decide|opaque|unsafe|implemented_by|extern|partial)\b'` across all Leech files returned **0 code hits** (only comments; `sorry` appears exclusively in `D5D6Uniqueness.lean` and `LadderE1.lean`).
- **Frozen F1 statements (`LeechZeros.lean`):** `git log -p` confirms `a_small`, `leech_zeta_has_zero_beyond_abscissa`, and `leech_zeta_infinitely_many_zeros_beyond_abscissa` are byte-identical to their initial frozen definitions; `LSeriesSummable` is proved for all $\Re s > 12$ so `LSeries` zeros cannot be Mathlib's junk value `0`.
- **M5 (`lean-m5/`):** Verified `diff -u` between `lean/` and `lean-m5/compat/` (proof-only Mathlib compatibility repairs; zero statement/definition changes). Independently checked `Ground.lean`'s 12×12 matrix `P` in Python: doubly-even self-dual binary Golay code with weight enumerator `{0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}`, and exact norm-4 count in `Lam = InB ∪ (InB + s)` = `1104 + 97152 + 98304 = 196560`.
- **Weakness W1 (`boxes_sepQ` uses `≤`, not `<`):** `LeechZeros51.lean:164-166` proves `1 / Rd_e + 1 / Rd_f ≤ |Im c_e - Im c_f|`. That proves pairwise disjointness of the **open** disks (sufficient for `leech_LSeries_zeros_M3p` because each zero lies in the open disk), NOT formally of the **closed** disks (tangent closed disks would satisfy `≤`). Both `README.md:81` (`51 disques fermés deux à deux disjoints`) and `paper:249-253` overstate what `boxes_sepQ` formally proves (though numerically the actual closed-disk gap is `2.9515 > 0`).
- **Weakness W2 (`D5`/`D6` summary table overstatement):** `paper:132` lists `D5, D6 (zeros of A2, E8 energies) | A, conditional | RH, GRH as hypotheses`. While `paper:576-578` notes `S1, S2` still have `sorry`, the table omits that `D5`/`D6` in `D5D6Uniqueness.lean` only check the 10-line algebraic factorisation of `a2EnergyCont`/`e8EnergyCont` without connecting them to the $A_2$ or $E_8$ lattice sums.

### Attack 2 — Can the Verification Controls Be Fooled?
**Verdict: `défaut` (4 distinct bypasses demonstrated with exit code 0)**

1. **Defect D2a — `repro/numeric.py` accepts falsified `re_lower_bound`, `winding`, and `margin` in archived JSON certificates:**
   - Cause: `verdicts(x)` (`repro/numeric.py:17-22`) only compares `(center, half_side, certified_exactly_one_zero)` or `(sigma0, certified)`.
   - Repro: On a throwaway copy of the repository, set `certificate_1000.json["boxes"][45]["re_lower_bound"] = 13.4000`, `winding = "FALSIFIED_WINDING"`, and `certificate_dominance.json["results"][0]["margin"] = "999999.0 (FALSIFIED)"`, then run `python -I repro/numeric.py`.
   - Output:
     ```text
     PASS  51 zeros certified (Arb, argument principle)  [69 s]  certificate_1000.json: same verdicts, enclosures printed differently
     PASS  no zero for Re s >= 13.412 (Arb)  [1 s]  certificate_dominance.json: same verdicts, enclosures printed differently
     RESULT: ALL PASS  (rc=0)
     ```
2. **Defect D2b — `repro/numeric.py` substring check `"OK" in out` passes `"NOT OK"`:**
   - Cause: `repro/numeric.py:79` uses `prints("OK")`.
   - Repro: Replace `paper/leech_a_la_main_check.py` with `print("EVERYTHING FAILED - NOT OK")` and run `python -I repro/numeric.py`.
   - Output: `PASS  hand demonstration, all numbers  [0 s]  expected output: OK` (`rc=0`).
3. **Defect D2c — `lean/leech_m3p_verify_krawczyk.py` (via `repro/numeric.py`) accepts enlarged disks and 51 identical duplicate disks:**
   - Cause: `leech_m3p_verify_krawczyk.py` never checks pairwise disjointness, never checks `Re s > 12` (only `sig_lo - 7 > 0`), and prints `d_list` without asserting it.
   - Repro 1: Double disk #0's radius in `LeechZeros51.lean` (`Rd: 24727 -> 12363`); `repro/numeric.py` returns `PASS 51 Lean disks, one zero each (Arb, Krawczyk) ... ALL OK 51 / 51`.
   - Repro 2: Feed 51 identical copies of disk #0 to `lean/leech_m3p_verify_krawczyk.py`:
     ```text
     51 DUPLICATE DISKS rc: 0 last line: ALL OK 51 / 51
     ```
4. **Defect D2d — `repro/lean.sh` & `repro/check_axioms.py` bypasses:**
   - **Live Mutant L1:** Append `axiom redteam_bogus_axiom : False` and `theorem redteam_bogus_sorry : False := by sorry` to `lean/FrustratedOptimality/LeechZeros.lean` and run the `repro/lean.sh` gates (`lake build`, `lake env lean ../repro/Axioms.lean`, `repro/check_axioms.py`, `leanchecker`):
     ```text
     13/13 theorems use only the three standard axioms
     MUTANT L1 RESULTS: build=0 lean=0 check_axioms=0 leanchecker=0
     ```
     Every gate exits `0` because `lake build` only warns on `sorry`, `leanchecker` permits `sorryAx` and custom axioms, and `Axioms.lean` only audits 13 named theorems rather than all declarations in the built modules.
   - **Live Mutant L2 (control):** Replacing `leech_zeta_has_zero_beyond_abscissa`'s proof with `sorry` IS properly caught (`FAIL ... ['Classical.choice', 'Quot.sound', 'propext', 'sorryAx']`, `12/13`, `rc=1`).
   - **`check_axioms.py:9` overwrite bug:** In Python's dict comprehension `found = {n: ... for n, a in re.findall(...)}`, a second line `'X' depends on axioms: [propext]` overwrites an earlier `'X' depends on axioms: [propext, sorryAx]` (`Overwrite-last-match attack rc: 0 out: PASS FrustratedOptimality.Leech.a_small ['propext']`).

### Attack 3 — Independent Numeric Recomputation & Remainder Bounds
**Verdict: `défaut` on `.4f` lower-bound rounding in `certify_1000.py`/`certify_Z.py`; `rien trouvé` on underlying mathematics**

- **Independent script (`python3 -I repro/independent_check_antigravity.py`):**
  ```text
  PASS 3-way coefficient check n=1..100: a(1)=0, a(2)=196560, a(3)=16773120
  PASS exact-rational argument principle around M3 zero: winding = [1.000000000 +/- 3.32e-11]
  INFO certify_Z.py float corner mismatches on zero #1: []
  Dominance check sigma=13.412: margin = [0.016025274690214 +/- 5.68e-16], certified(>0)=True, negative(<0)=False
  Dominance check sigma=13.411: margin = [-0.001202466859189 +/- 5.36e-16], certified(>0)=False, negative(<0)=True
  ```
- **Hand verification of remainder bound & extra checks:**
  - Deligne + $d(n)\le 2\sqrt{n}$ tail bound in `certify_Z.py`: $|\tau(n)| \le d(n) n^{11/2} \le 2 n^6$, so $|\sum_{n>N}\tau(n)n^{-s}| \le 2\int_N^\infty x^{6-\sigma_{\min}}dx = 2N^{7-\sigma_{\min}}/(\sigma_{\min}-7)$. Valid; `acb(arb(0, tail), arb(0, tail))` conservatively encloses the disk. Float corner closure across all 51 boxes of `certify_1000.py`: **0 mismatches** (exact by Sterbenz's lemma + power-of-2 $K$).
  - Independent Arb sign-change check for A3 extremal root $h(\sigma)$: $h(12.92634170047337) = -3.559\times 10^{-16} < 0$, $h(12.92634170047338) = +2.1101\times 10^{-15} > 0$.
- **Defect D1 — Round-up bug invalidates the claimed `Re s > 12.6864` for the Arb square:**
  - `experiments/F1_leech_zeros/certify_1000.py:53` (and `certify_Z.py:52`) prints `format(s0.real - h, '.4f')`, which **rounds up** lower bounds for **24/51** boxes in `certificate_1000.json` (and 1/3 in `certificate.json`).
  - For box #45: `center = 12.696350753612059`, `half_side = 0.01`, so `re_lower_bound = 12.686350753612059 < 12.6864`.
  - Yet `certify_1000_output.txt:46` prints `CERTIFIED: exactly one zero, Re s > 12.6864`, and this false claim for the Arb square propagated into `README.md:56`, `LL.md:76-77` (LL-12), `paper/frustrated_optimization_programme.tex:158, 192, 760`, and `paper/optimisation_frustree_programme_fr.tex:167, 217, 817`.
  - Note: Corollary 3.3 (`0.686 < φ < 1.412`) remains valid, and the **Lean** theorem `leech_LSeries_zero_re_gt_F6` IS valid (Lean disk #45 has radius `1/6150`, giving `Re s > 12.6961 > 12.6864`).
- **Minor numerical weaknesses (W4):**
  - `paper:165` (and FR `:177`) reports minimum Im gap between consecutive Arb **squares** as `2.95`; the actual gap between consecutive squares (subtracting `2 * 0.01`) is `2.931518` (`2.951518` is the gap between centers / Lean disks).
  - `certify_Z.py` computes `sig_min` and `7 - sig_min` in binary64 `float` before `arb(...)` (harmless given the `0.068 h` slack); `leech_m3p_verify_krawczyk.py:63` drops the $2^{-256}$ rounding radius of `A/10^18` via `.mid()`; `verify.py` prints `|Z2(r)|` without asserting it and stores 30 digits (not 90) in `zeros_re_gt_12_verified.json`.

### Attack 4 — Literature Attribution
**Verdict: `rien trouvé` (confirmed directly on sources)**

- Fetched `https://arxiv.org/pdf/1501.02045` (Nakamura–Pańkowski, published in *J. Math. Anal. Appl.* 433 (2016) 566–577). Confirmed verbatim: **Corollary 1.6** (p. 3) and **p. 4** explicitly name $\zeta(s; L_{24})$ and prove infinitely many zeros for $\sigma > 12$, citing `[24, Fig. 1]` = N. V. Proskurin, *On the zeros of the zeta function of the Leech lattice*, *J. Math. Sci.* 193 (2013) 124–128 (translation of *Zap. Nauchn. Semin. POMI* 404 (2012) 214–221). Bombieri & Ghosh (2011) verified via Math-Net.Ru (`rm9410`).

### Attack 5 — What `SHA256SUMS` Guarantees and Does Not Guarantee
**Verdict: `faiblesse` (expected limits + untracked-file gap)**

- Guarantees: exact byte integrity of all 1,505 git-tracked files at the commit that last updated `SHA256SUMS`, plus detection of newly tracked files (`NOT LISTED`) via `repro/sha256.py check`.
- Does **not** guarantee: (a) absence of **untracked** files on disk (`git ls-files` ignores untracked `.lean`/`.olean`/`.py` files); (b) authenticity against a repository compromise (no detached signature / external hash anchor in the repo); (c) integrity of external build inputs (`elan` binary, Lean toolchain, ~5 GB precompiled Mathlib `.olean` cache fetched by `lake exe cache get`, or `TauCeti` in `lean-m5/`).

### Attack 6 — Unsupported / Contradictory Claims in Documentation
**Verdict: `défaut` (non-existent CI workflow) + `faiblesse` (internal contradictions)**

1. **Defect D3 — `.github/workflows/lean.yml` does not exist:**
   - `REPRODUCE.md:117-121` claims `.github/workflows/lean.yml` runs Level 2 on GitHub Actions with hash-verified `elan` and Lean.
   - `ls .github/workflows/` shows ONLY `reproduce.yml` (whose line 1 reads `# Lean (levels 2 and 3) is not run here: too large.`), and `git log --stat -- .github/workflows/` confirms `lean.yml` has never existed in the repository.
2. **Weakness W3 — Stale/contradictory text on `rust/frustopt` and `D5`/`D6`:**
   - `paper/frustrated_optimization_programme.tex:591-592, 620` (and FR `:632, 664`) and `rust/frustopt/Cargo.toml:5` state that `frustopt`'s Certify layer is `"not implemented"` / `"10 unit tests"`, contradicting Section 9 (`paper:785`) and the actual crate (`cert.rs`, `interval.rs`, `cert_c.rs`, 24 unit tests).
   - `README.md:174` claims D5/D6 depend on RH/GRH `"importées de l'archive Lean d'Alpöge–Claude"`, contradicting `paper:578` (`"We do not rely on the 2026 Lean archive"`) and `D5D6Uniqueness.lean` (which takes `hRH`/`hGRH` as plain function parameters).

---

## 3. Recommended Follow-Up Fixes (Not Applied in This Audit PR)

1. Replace `format(s0.real - h, '.4f')` in `certify_1000.py` and `certify_Z.py` with floor rounding (e.g. `math.floor((s0.real - h) * 1e4) / 1e4`) and update `12.6864` → `12.6863` (or `12.68635`) for the Arb square in `README.md`, `LL.md` (LL-12), and both papers (and `2.95` → `2.93` for the square Im gap).
2. Harden `repro/numeric.py` (`verdicts` must check `re_lower_bound` within tolerance and verify `winding` encloses 1; `prints("OK")` should match exact line `^OK$`) and `lean/leech_m3p_verify_krawczyk.py` (assert `c.re - r > 12`, pairwise disjointness, and `d_list < r`).
3. Harden `repro/lean.sh` & `repro/check_axioms.py` (fail on any `sorry` warning or audit all declarations in the built modules via environment inspection, as done in `LEECH_KERNEL_REPLAY.md`; reject duplicate `#print axioms` lines in `check_axioms.py`).
4. Remove the phantom `.github/workflows/lean.yml` description from `REPRODUCE.md` (or add the workflow), clarify `boxes_sepQ` ("open disks" vs `<`), and reconcile the stale `frustopt` / `D5, D6` passages in `paper/` and `README.md`.
