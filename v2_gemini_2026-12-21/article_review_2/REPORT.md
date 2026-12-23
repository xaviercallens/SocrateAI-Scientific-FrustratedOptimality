# Second Cross-Family Referee Report (`AGY_RELECTURE_2`)

- **Target commit:** `30704fab03d48068954f6f8e34bd5b9262b6dceb` (`origin/main` after PR #12 *Article V1 corrections*, superseding `b101fe6`)
- **Prior report checked against:** `v2_gemini_2026-12-21/article_review/{REPORT.md,NOTE.md}` (commit `45858fd`) and `paper/CHANGES_V1.md` (T1–T8)
- **Documents reviewed:**
  1. `paper/article_charged_lattice_zeros.tex` (English, authoritative; 516 lines)
  2. `paper/article_charged_lattice_zeros_fr.tex` (French translation; 503 lines)
  3. `paper/cristaux_a_la_main_fr.tex` (French teaching companion; 584 lines) and `paper/cristaux_a_la_main_check.py`
  4. `experiments/F32_dominance/E2_exact/{coef.py,domx.py,output.txt}` and `repro/check_mellin_lemma.py`
- **Verifier / environment:** Independent cross-family referee — Antigravity / Gemini (Google), Linux 6.18.65 x86_64 (4 vCPUs, 15 GiB RAM), Python 3.12.16, `python-flint 0.9.0` (Arb), `mpmath 1.4.1`, `xelatex` not installed on this VM (`.tex` sources audited directly; PDF regeneration not re-run locally).
- **Date (UTC):** 2026-12-21.
- **Rules observed:** Producer != verifier; zero edits outside `v2_gemini_2026-12-21/article_review_2/`; no tier promoted (all tiers remain proposed; human decision only); no direct write to `main`.

---

## Executive Verdicts

| Document | Verdict | Summary |
|---|---|---|
| `paper/article_charged_lattice_zeros.tex` (EN, authoritative) | **minor revision** | Substantial improvement over `45858fd`: 17 of 19 findings from Report 1 are fully fixed and PR #12 (T1–T8) resolved the Mellin pole at $s=0$, framing, provenance disclosure, and initial literature check. Remaining items are bounded: one protocol inaccuracy (line 387), minor bibliographic/consistency polish, and pre-submission human-review / unread-$^\dagger$ / archive-version items already tracked in `paper/RELEASE_CHECK.md`. |
| `paper/article_charged_lattice_zeros_fr.tex` (FR translation) | **major revision** | Stale snapshot predating PR #12 (T1–T8). Contains **8 substantive mathematical/epistemic divergences** from the authoritative English article, including wrong quantifier in Thm 4(c) (`c_2 \ge 0` vs `c_2 > 0`), omitted pole at $s=0$ in Lemma 6, missing *How much evidence is this?* and F40 provenance caveats, missing 7 bibliography entries (T6), and citation of the unpublished draft `version 3.15.0`. |
| `paper/cristaux_a_la_main_fr.tex` + `cristaux_a_la_main_check.py` (FR companion) | **minor revision** | Clear and pedagogically strong overall, and `cristaux_a_la_main_check.py` runs cleanly (`rc=0`). However, Appendix A contains **one false mathematical statement** (`8\cdot 3^{-s}` is claimed to equal `8/3` on $\Re s=1$ at $s=1+ikT_2$, line 464 — only its modulus is `8/3`), **one wrong rounding** (`f(1.46) \approx -0.02` vs true `-0.0293`, line 462), **one solution gap** in Ex. 8.5 (`ex:thetatail`, lines 540–542), outdated Mellin pole text (lines 380–381), and several printed numbers not asserted in `cristaux_a_la_main_check.py` despite Abstract line 41. |

---

## Task 1 — Follow-Up on All 19 Findings of Report 1 (`45858fd` → `30704fa`)

| # | Report 1 Finding (Severity) | Status at `30704fa` | Location in EN `.tex` | Notes / Any New Issue Introduced |
|---:|---|---|---|---|
| 1 | Table 2 omitted 3 zeros in `1.52 < \sigma < 1.55` (blocking) | **Fixed** | Lines 180–200, 214 | All 13 zeros now listed (`k = 9*, 16*, 19*` marked and plotted as open squares in Fig. 1); caption accurately states scan domains. Independently verified to 4 decimals (Task 3). |
| 2 | Rational `T_2 = 9.0647202836` vs `2\pi/\log 2` in Thm 3 (blocking) | **Fixed** (minor abstract note) | Lines 146, 359–361 | Thm 3 explicitly states the rational `T_2` and `0 < 2\pi/\log 2 - T_2 < 5.5\cdot 10^{-11}` (exact: `5.4388e-11`); Abstract line 43 still writes `T_2 = 2\pi/\log 2` informally (Finding EN-4). |
| 3.1 | Missing Mellin formula & tail bound proof (blocking) | **Fixed** (enhanced in PR #12 T1) | Lines 319–339 | Full Lemma 6 + proof + `repro/check_mellin_lemma.py` (`ALL OK`), including simple pole at $s=0$ (residue $-1$) and $Z_{\mathrm{NaCl}}(0) = -1$. Note: CsCl/ZnS Mellin formulas remain pointer-only (line 339). |
| 3.2 | "No human has checked the proofs" / submission readiness (blocking) | **Deferred (pre-submission)** | Lines 26, 51, 108, 404, 456 | Intentionally honest draft disclosure; tracked in `paper/RELEASE_CHECK.md` as a pre-submission human gate. |
| 4 | NaCl torus-checker variant not documented (important) | **Fixed** | Lines 127, 309–315 | Dedicated paragraph explains `n \le M = 30`, `N = 4000`, `B_1` only, `F33` script path, and `repro/torus_partition_check.py`. |
| 5 | `F32_dominance` float `f64` margins (important) | **Fixed** | Lines 107, 267–273 | Superseded by `experiments/F32_dominance/E2_exact` (exact integers + rational `\sigma` in Arb), replayed and cross-checked in Task 4. |
| 6.1 | Single precision/cutoff cited for F37e and F40 (important) | **Fixed** | Lines 155, 356 | Now explicitly separates `500` bits / `[1, 120]` (`t \le 11.1 T_2`) and `1000` bits / `[1, 240]` (`t > 11.1 T_2`). |
| 6.2 | Protocol controls overgeneralized across rounds (important) | **Partially fixed** | Lines 384–397 | Planted witness failure (`Z + \varepsilon 1.3^{-s}` → `Z(s)(s-s_0)/(s-s_1)`) is now accurately reported (lines 395–397), but line 387 still overgeneralizes (`f40.py` does not include $k=1$; `f37c.py` does not run a planted zero). See **Finding EN-1**. |
| 7 | Failed ZnS strip margins described as tree minima (important) | **Fixed** | Lines 122, 128, 460 | Explicitly states checker stops at first failing leaf (after 47 to 645 leaves), not a minimum over the tree. |
| 8 | Abstract/Table 3 overstatement of cross-family coverage (important) | **Fixed** | Lines 49–51, 142–143, 415, 417 | Explicitly discloses NaCl Thm 2 not replayed cross-family and F37e in-sample replayed only on reduced pieces. |
| 9 | Missing hypotheses in Lemma `pieces` (important) | **Fixed** | Lines 341–355 | Adds `|u|=1`, `0 < \rho < R_0`, analyticity on `|s-c| \le R_0`, explicit principal value `\mathrm{Arg}`. |
| 10 | Missing hypotheses in Lemmas `slack` and `box` (important) | **Fixed** | Lines 280–305 | Adds `3/2 < \sigma_1 < \sigma_2` in Lemma `slack` and `h_j \ge 0` in Lemma `box`. |
| 11 | Minor mathematical imprecisions (Madelung, Bohr torus, SW09, DH36) (important) | **Fixed** | Lines 68–69, 74–78 | Adds `-\sqrt{3}` scaling for CsCl/ZnS, `P(s)L(s,\chi)` for SW09, integral form for DH36, half-plane of absolute convergence for Bohr torus. |
| 12 | Lean modules list & Thm 4(c) `c_2 > 0` (important) | **Fixed** | Lines 227, 231–235 | Lists all modules (`CrystalDensity`, `InfiniteZeros`, `RelativeDensity`, `ZeroCount`, `ZeroUpperBound`, `ZeroCountTwoSided`); derives `c_2 \ge c_1 > 0` cleanly from Lean's `c_2 \ge 0`. |
| 13 | Thm 2 printed points vs 300-bit Newton centres (minor) | **Fixed** | Lines 133, 142, 380–381 | Explicitly states `|c - p| < 5\cdot 10^{-14}` (line 133; `4\cdot 10^{-14}` on line 380) and `c = p` for NaCl. |
| 14 | Table 2 `k=20` offset rounding (`+0.004`) (minor) | **Fixed** | Lines 190, 213 | Now `+0.004` (`+0.003516`) and `20.004` in Fig. 1. |
| 15 | NaCl margin in Table 1 (`0.106`) (minor) | **Fixed** | Line 119 | Corrected to `0.106`. |
| 16 | Rouché RHS numbers for ZnS and CsCl (minor) | **Fixed** | Lines 379–380 | Explicit inequalities printed for all three crystals (`3.4e-13 < 6.6e-8`, `2.6e-13 < 7.8e-9`, `2.0e-13 < 1.0e-8`). |
| 17 | Notation & numbering (`\mathcal{R}`, `R_1`, `\Delta`, `K_n`, non-multiplicativity, `remark` counter) (minor) | **Fixed** | Lines 19, 70–71, 366–367 | Cleanly disambiguated; 2-line proof of non-multiplicativity added; Theorems numbered 1–4 cleanly. |
| 18 | Bibliography errors (`SS18`, `BM08`, `BST23`, `$^\dagger$`) (minor) | **Fixed** (minor sort slip) | Lines 488–514 | `SS18` fixed to *Math. Ann.* 371 (2018) 1191–1227; `BM08`, `BST23` fixed; `$^\dagger$` added to `BG11`; 7 new refs added (T6). Minor alphabetical slip on lines 495–497 (`BG64, BST22` after `BST23`). |
| 19 | Unread `$^\dagger$` references & repository version metadata (minor/pre-sub) | **Partially fixed** | Lines 448–451, 475–478, 514 | Unpublished `3.15.0` removed from EN article (now cites `3.14.0` + `[version of reference to be fixed]`), though `.zenodo.json`/`CITATION.cff` still sit at `3.9.0` and `README.md` still links draft DOI `25485659` (documented in `paper/RELEASE_CHECK.md`). Unread `$^\dagger$` refs remain a pre-submission item. |

---

## Task 2 — Audit of New Material in Section 3 (EN Article) Against Code & Outputs

1. **Lemma 6 (*Mellin representation*, lines 321–339):**
   - **Replay of `repro/check_mellin_lemma.py`** (log `01_check_mellin_lemma.log`, `rc=0`): `ALL OK`, bit-identical match with `repro/check_mellin_lemma_output.txt`.
   - **Independent Arb verification** (`independent_review2_checks.py` §1, log `04_independent_review2_checks.log`):
     - Analytic $\theta_2^3$ prefactor: $(2(1+e^{-2\pi})/(1-e^{-4\pi}))^3 = 8.044986540 < 8.05$ (**verified**).
     - On $\tau \in [1, 10]$: $\max |\theta_4(\tau)^3 - 1|/e^{-\pi\tau} = 6.0000000 \le 6 < 6.01$ and $\max \theta_2(\tau)^3 / e^{-3\pi\tau/4} = 8.0449025 < 8.05$ (**verified**).
     - Exact tail integral $\int_T^\infty (6.01 \tau^{5/2} e^{-\pi\tau} + 8.05 \tau e^{-3\pi\tau/4})\,d\tau$ vs $32 e^{-0.7\pi T}$:
       - $T = 40$: `1.61785e-39` vs `2.00730e-37`, ratio = `0.00805983` (matches article line 335: `8 \cdot 10^{-3}`)
       - $T = 80$: ratio = `2.994e-5`
       - $T = 120$: ratio = `8.373e-8`
       - $T = 240$: ratio = `1.089e-15`
     - Pole/residue at $s = 0$: `s * Lambda(s)` at $s = 10^{-12}$ gives `-0.99999999999968 +/- 1.35e-15`; `Z_NaCl(1e-12) = -1.000000000001403 +/- 2.90e-16` ($Z_{\mathrm{NaCl}}(0) = -1$); `-Z_NaCl(1/2) = 1.747564594633182190636 +/- 2.13e-22`; `Z_NaCl(3) = -4.7884437138914220274 +/- 4.10e-20`.
   - **Verdict on Lemma 6:** Mathematically sound and independently confirmed. (Minor note: `|\theta_4(\tau)^3 - 1| \le 6 e^{-\pi\tau}` already holds with exact constant `6`, since alternating signs make the higher terms strictly decrease the modulus for $\tau \ge 1$; `6.01` is safe.)

2. **NaCl torus-checker variant paragraph (lines 309–315):**
   - Verified against `experiments/F33_torus_cert/E1/check_cert.py` (`N = 4000`, `M = 30`, $\pi(30) = 10$ primes $\implies \T^{10}$, $B_1$ only, exact box/sub-box partition checked by `repro/torus_partition_check.py`). Matches code accurately.

3. **Rational $T_2 = 9.0647202836$ in Theorem 3 (lines 146, 359–361):**
   - Verified in both `experiments/F37_harmonic_localisation/E1/f37c.py` and `experiments/F40_beat_outofsample/E1/f40.py`: both use `Fr("9.0647202836")`.
   - Independent check: $2\pi/\log 2 - 9.0647202836 = 5.4387619 \times 10^{-11} \in (0, 5.5\times 10^{-11})$, and $16.1 \times (2\pi/\log 2 - T_2) = 8.7564 \times 10^{-10} < 10^{-9}$ (matches line 360).

4. **Controls listed under *Protocol* (lines 384–397):**
   - **Discrepancy found (Finding EN-1):** Line 387 says *"argument-principle rounds: a planted zero whose count must be found, and the known zero at $k=1$"*. Against actual code:
     - `experiments/F40_beat_outofsample/E1/f40.py` covers $11.1\,T_2 < t \le 16.1\,T_2$, so it **does not contain $k=1$**; furthermore, `f40.py`'s `planted` mode still carries the failed $Z + \varepsilon\cdot 1.3^{-s}$ witness while the passing $C2b$ control $Z(s)(s-s_0)/(s-s_1)$ lives in the separate script `f40_c2b.py`.
     - `experiments/F37_harmonic_localisation/E1/f37c.py` **does not run a planted zero** (its `PREREG3.md` explicitly states that it reuses the pilot `f37b.py` planted zero at $t = 4.53$ and marks this as a large-$t$ limit).

---

## Task 3 — Line-by-Line Number Audit (Table 2, Figure 1, Rouché, Dominance)

Independent recomputation (`independent_review2_checks.py` §2, log `04_independent_review2_checks.log`) using a completely independent **650-bit Arb Ewald incomplete-gamma evaluator** (`x.gamma_upper(s)`, zero Mellin quadrature) cross-checked against Arb Mellin (`|diff| <= 1.75e-50`) and **pure 180-digit `mpmath` Ewald** (zero FLINT, `|diff| = 1.335e-51` at `1.75 + 9.4i`, and verified at the zeros $k = 1, 9, 14$ with $|Z| \le 1.95\times 10^{-37}$):

| $k$ | Table 2 $\sigma$ | Independent $\sigma$ (15 digits) | Table 2 $t$ | Independent $t$ (15 digits) | Table 2 $t/T_2 - k$ | Independent $t/T_2 - k$ | Arb $|Z|$ | Match (Tab 2 & Fig 1) |
|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| 1 | 1.7521 | `1.75209738616538` | 9.4165 | `9.41645709877172` | +0.039 | `+0.038803` | `2.41e-57` | Exact (mpmath `3.1e-39`) |
| 4 | 1.6377 | `1.63766061755670` | 36.2358 | `36.2357702181157` | -0.003 | `-0.002550` | `1.16e-55` | Exact |
| 5 | 1.7018 | `1.70181050658968` | 45.2833 | `45.2832554180077` | -0.004 | `-0.004451` | `4.81e-56` | Exact |
| 8 | 1.6311 | `1.63107066206683` | 72.0795 | `72.0795372511607` | -0.048 | `-0.048344` | `6.51e-54` | Exact |
| 9* | 1.5397 | `1.53974617080028` | 81.2624 | `81.2623581774211` | -0.035 | `-0.035315` | `1.14e-54` | Exact (mpmath `4.4e-39`) |
| 10 | 1.6539 | `1.65387941785284` | 90.6638 | `90.6637761213554` | +0.002 | `+0.001828` | `8.79e-57` | Exact |
| 11 | 1.6384 | `1.63841821419756` | 99.8366 | `99.8366073529422` | +0.014 | `+0.013755` | `6.39e-63` | Exact |
| 14 | 1.6498 | `1.64984126850362` | 126.8904 | `126.890443495543` | -0.002 | `-0.001725` | `1.60e-63` | Exact (mpmath `2.0e-37`) |
| 16* | 1.5358 | `1.53578494795539` | 145.0871 | `145.087143179693` | +0.006 | `+0.005694` | `3.57e-55` | Exact |
| *17* | *1.6474* | `1.64735762297995` | *154.1457* | `154.145717090107` | +0.005 | `+0.005016` | `1.26e-55` | Exact |
| 19* | 1.5391 | `1.53911396445335` | 172.1294 | `172.129381950695` | -0.011 | `-0.011065` | `1.86e-57` | Exact |
| *20* | *1.7503* | `1.75026530019380` | *181.3263* | `181.326279181151` | +0.004 | `+0.003516` | `1.18e-55` | Exact |
| *21* | *1.6772* | `1.67717699783523` | *190.1613* | `190.161252998547` | -0.022 | `-0.021829` | `4.53e-58` | Exact |

- **All 13/13 rows of Table 2 and all 13 TikZ coordinates in Figure 1 (lines 212–214) match to full printed precision.**
- **Rouché `r\delta < 2\cdot 10^{-24}` (line 378):** independently verified across all three crystals (`NaCl`: `1.5555e-24`; `ZnS`: `1.3203e-24`; `CsCl`: `5.5545e-25`).
- **`\zeta_{\Z^3}` majorants:** `\zeta_{\Z^3}(1.51) = 632.1435436 +/- 4.88e-8` (matches line 356 `632.14\ldots`); `M_{\mathrm{NaCl}} = 124.4425`, `M_{\mathrm{ZnS}} = 105.6231`, `M_{\mathrm{CsCl}} = 44.4357`.

---

## Task 4 — Audit and Replay of `experiments/F32_dominance/E2_exact`

- **Code review (`coef.py`, `domx.py`):** Exact integer lattice shell enumeration up to $N = 20\,000$ (`R = 142`), rational grid $\sigma = k/2000$ converted via `arb(k) / arb(2000)`, conservative 3D integral shell tail bound $(R/(R-h))^{2\sigma} \cdot 4\pi (R-h)^{3-2\sigma}/(2\sigma - 3)$ with $h = \sqrt{3}/2$, evaluated in 200-bit Arb (`ctx.prec = 200`) with explicit strict sign checks (`m > 0`). No `f64` floats enter the certifying path.
- **Full replay** (`03_f32_e2_exact_domx.log`, `rc=0`, `27.10s`): exact match with archived `experiments/F32_dominance/E2_exact/output.txt`.
- **Independent recomputation** (`independent_review2_checks.py` §3, log `04_independent_review2_checks.log`):
  - `NaCl`: $\sigma = 2.2900$ (`4580/2000`) margin `+4.623146e-3 > 0` (certified); $\sigma = 2.2895$ margin `-2.872677e-4 < 0`.
  - `CsCl`: $\sigma = 2.3630$ (`4726/2000`) margin `+7.553964e-5 > 0` (certified); $\sigma = 2.3625$ margin `-3.192377e-4 < 0`.
  - `ZnS`: $\sigma = 2.2065$ (`4413/2000`) margin `+3.394573e-4 > 0` (certified); $\sigma = 2.2060$ margin `-4.651827e-5 < 0`.
- **Verdict on Task 4:** Confirmed.

---

## Task 5 — Paragraph-by-Paragraph Comparison of the French Translation (`article_charged_lattice_zeros_fr.tex`)

The French translation was not synchronized after PR #12 (T1–T8). It exhibits **8 substantive mathematical/epistemic divergences** from `article_charged_lattice_zeros.tex` (Finding **FR-1**, severity **important** → verdict **major revision**):

1. **Abstract (FR lines 35–48 vs EN lines 32–52):**
   - FR says *"s'annulent"* (deterministic) instead of EN *"can vanish"* (line 36).
   - FR omits item *(ii) Zeros* (EN line 41) from the numbered summary.
   - FR states alignment as *"prédit avant le calcul"* without mentioning the $p = 0.2$ single-zero out-of-sample caveat or reframing it as an observation (EN lines 44–45).
   - FR omits that in-sample alignment ($t \le 11.1\,T_2$) was replayed only on a reduced set of pieces (EN lines 50–51).
2. **Missing *How much evidence is this?* section & F40 provenance caveat (EN lines 164–178 vs FR absent; FR line 463):**
   - The entire statistical/provenance discussion (including that `scan_nacl.txt` contained $k=14$ two days before `prereg/F40`, making the out-of-sample test *"blind by declaration only"*) is absent from FR.
   - FR Section 6 item 3 (line 463) still calls the alignment a *"loi"* and lacks the provenance caveat.
3. **Theorem 4(c) quantifier error (FR line 221 vs EN line 227):**
   - FR states `$c_2 \ge 0$` in the main theorem statement instead of `$c_2 > 0$` (EN lines 227, 234–235).
4. **Lemma 6 (*Mellin representation*, FR lines 328–339 vs EN lines 321–339):**
   - FR still claims `$\Lambda$ est holomorphe sur $\C \setminus \{0\}$` without stating that $s=0$ is a simple pole of residue $-1$, that $Z_{\mathrm{NaCl}}$ is entire with $Z_{\mathrm{NaCl}}(0) = -1$, or referencing `repro/check_mellin_lemma.py`.
   - FR uses `6 e^{-\pi\tau}` instead of EN `6.01 e^{-\pi\tau}` and omits the explicit intermediate bounds $(\log\tau)^j/j! \le \tau$ and $\tau^{\Re c - 1} \le \tau^{3/2}$.
5. **Table 1 caption (FR lines 128–132 vs EN line 129):**
   - FR omits *"All margins are rigorous lower bounds computed in ball arithmetic (Arb), not floating-point margins."*
6. **Lemma `one zero` remark (FR line 384 vs EN lines 377–378):**
   - FR omits the explanatory remark clarifying why the redundant $r\delta$ term appears on the left-hand side (`r\delta < 2\cdot 10^{-24}`).
7. **Section 5 (*Related work*) & Bibliography (FR lines 435–501 vs EN lines 426–514):**
   - FR is missing all 7 references added in T6 (`PT35`, `BG64`, `McP16`, `ST22`, `BST22`, `RY24`, `RS26`) and the rewritten *"What we did not find, and how we searched"* methodology paragraph.
8. **Section 7 (*Data, code and disclosure*, FR line 476 vs EN lines 475–478):**
   - FR still cites the **unpublished draft `version 3.15.0`** instead of `3.14.0 (25466128)` + `[version of reference to be fixed before submission]`.

---

## Task 6 — Audit of the French Teaching Companion (`cristaux_a_la_main_fr.tex` + `cristaux_a_la_main_check.py`)

- **Replay of `paper/cristaux_a_la_main_check.py`** (`02_cristaux_a_la_main_check.log`, `rc=0`): every assertion currently in the script passes.
- **Mathematical & coverage defects found (Findings COMP-1 through COMP-5):**
  1. **False statement in Appendix A (`cristaux_a_la_main_fr.tex:464`, Ex. 4.2 *Ajouter une couche*) — important:**
     - Text: *"Sur $\Re s=1$, $|-6+12\cdot 2^{-s}|$ ne s'annule qu'aux $kT_2$ où le terme $8\cdot 3^{-s}$ vaut $8/3 \ne 0$"*.
     - **Refutation:** For $k \ne 0$ ($s = 1 + i k T_2$), $3^{-s} = \frac{1}{3} e^{-i k T_2 \log 3}$ is non-real because $\log 3 / \log 2 \notin \mathbb{Q}$. For $k=1$, $8\cdot 3^{-(1+iT_2)} = -2.2956318 + 1.3569029\,i \ne 8/3$ (`04_independent_review2_checks.log`). Only its **modulus** equals $8/3$: $|8\cdot 3^{-s}| = 8/3 \ne 0$.
  2. **Wrong numerical rounding in Appendix A (`cristaux_a_la_main_fr.tex:462`, Ex. 4.2) — minor:**
     - Text: *"$f(1{,}45)\approx +0{,}02$, $f(1{,}46)\approx -0{,}02$"*.
     - **Refutation:** $f(1.45) = +0.0187949 \approx +0.02$, but $f(1.46) = 12\cdot 2^{-1.46} + 8\cdot 3^{-1.46} - 6 = \mathbf{-0.0293162} \approx \mathbf{-0.03}$ (not `-0.02`).
  3. **Solution gap in Appendix A (`cristaux_a_la_main_fr.tex:384–388, 540–542`, Ex. 8.5 `ex:thetatail`) — important:**
     - The statement asks the student to prove $\theta_2(\tau) \le 2 e^{-\pi\tau/4}(1+e^{-2\pi})/(1-e^{-4\pi})$ and deduce $\int_T^\infty (\tau^{\Re c-1}|\theta_4^3-1| + \tau^{1/2-\Re c}\theta_2^3)\,d\tau \le 32 e^{-0.7\pi T}$ for $T \ge 40$.
     - The solution (lines 540–542) omits the derivation of the $\theta_2$ geometric factor AND abruptly writes $\int_T^\infty (6\tau^{5/2} e^{-\pi\tau} + 8.05\tau e^{-3\pi\tau/4})\,d\tau \le 32 e^{-0.7\pi T}$ — introducing an extra factor $\tau$ (which comes from $(\log\tau)^j/j! \le \tau$ for the $j$-th Taylor derivative!) and the hypothesis $\frac12 \le \Re c \le \frac52$, **neither of which appeared in the exercise statement**!
  4. **Outdated Mellin pole wording (`cristaux_a_la_main_fr.tex:380–381, 534`) — minor:**
     - Does not state that $-1/s$ is a simple pole of residue $-1$ whose cancellation with $1/\Gamma(s)$ makes $Z_{\mathrm{NaCl}}$ entire with $Z_{\mathrm{NaCl}}(0) = -1$ (now in EN Lemma 6 after PR #12 T1).
  5. **Abstract claim vs `cristaux_a_la_main_check.py` coverage & comment numbering (`cristaux_a_la_main_fr.tex:41`, `cristaux_a_la_main_check.py`) — minor:**
     - Abstract line 41 claims *"Tous les nombres de ce document sont recalculés par `cristaux_a_la_main_check.py`"*. In fact, `f(1.45)`, `f(1.46)`, `\sigma^\ast \approx 1.4539` (lines 462–463), `c^\ast \approx -0.825` (line 488), `|Z(1.9+9.4i)| \approx 0.89` (line 313; exact `0.887535`), and `6 e^{-10\pi} \approx 1.4\cdot 10^{-13}` (line 545; exact `1.3627e-13`) are not asserted in `cristaux_a_la_main_check.py` — which is precisely how the `-0.02` rounding error slipped through.
     - Also, comments in `cristaux_a_la_main_check.py` refer to `Ex. 5.6` and `Ex. 6.4`, whereas in the `.tex` (because `admis` shares the `theorem` counter with `exercice`) those are Exercice 5.5 (`ex:gain`) and Exercice 6.6; and in Ex. 5.5 (line 264) it helps to note explicitly that $a(1) = -6 < 0$ is why maximizing $\Re(\dots)$ gives the worst-case opposition to $-6$.

---

## Task 7 — Literature Audit (`DH36`, `SW09`, `BJ30`, `JT45`, `BM08`, `BST23`, `SS18`, plus T6 refs)

Every description in Section 1 and Section 5 of `article_charged_lattice_zeros.tex` was checked against verified bibliographic metadata:

| Key | Bibliographic Data Checked | Description in Article | Assessment |
|---|---|---|---|
| `DH36` | Davenport & Heilbronn, *J. London Math. Soc.* 11 (1936) 181–185, 307–312 | Hurwitz $\zeta(s,a)$ ($0<a<1$, $a\ne 1/2$ rational or transcendental) and integral binary quadratic forms of class number $>1$ have infinitely many zeros in $\Re s > 1$. | **Accurate** (marked `$^\dagger$` unread). |
| `SW09` | Saias & Weingartner, *Acta Arith.* 140 (2009) 335–344, Th. 4 | Periodic Dirichlet series vanish infinitely often in $1 < \Re s < 1 + \eta$ unless of form $P(s)L(s,\chi)$ with $P$ a Dirichlet polynomial. | **Accurate** (fixed from Report 1). |
| `BJ30` | Bohr & Jessen, *Acta Math.* 54 (1930) 1–35; II, 58 (1932) 1–55 | Cited on line 77 for value-distribution theory of Bohr and Jessen, right after *"Bohr's theory of almost periodic Dirichlet series"*. | **Accurate** (minor: Bohr's earlier almost-periodic Dirichlet series papers, e.g. Bohr 1919/1922, are not separately cited; marked `$^\dagger$`). |
| `JT45` | Jessen & Tornehave, *Acta Math.* 77 (1945) 137–279 | Relates density of zeros in a strip to the Jessen function $\varphi(\sigma)$ (mean of $\log|F_\sigma|$). | **Accurate** (marked `$^\dagger$`). |
| `BM08` | Bombieri & Mueller, *Forum Math.* 20 (2008) 359–385 | Studies zeros of certain Epstein zeta functions. | **Accurate** (fixed from Report 1; marked `$^\dagger$`). |
| `BST23` | Bétermin, Šamaj & Travěnec, arXiv:2307.06002 (2023) | Infinite series of off-critical zeros of 1D lattice energies near $\zeta(s)$. | **Accurate** (fixed from Report 1). |
| `SS18` | Strömbergsson & Södergren, *Math. Ann.* 371 (2018) 1191–1227, arXiv:1305.1333 | Location of zero-free half-plane of a random Epstein zeta function. | **Accurate** (fixed from Report 1). |
| `PT35`, `BG64`, `McP16`, `ST22`, `BST22`, `RY24`, `RS26` | Verified via web search: `PT35` (*Proc. LMS* (2) 39 (1935) 372–384), `RY24` (*JMAA* 530 (2024) 127590), `RS26` (Robles-Navarro & Schwerdtfeger, arXiv:2612.10574, Dec 2026: inhomogeneous Epstein Bessel expansions, trivial zeros in App. C only). | Described conservatively and accurately (lines 431–438). | **Accurate**; only a minor alphabetical sorting slip on lines 495–497 (`BG64`, `BST22` placed after `BST23`). |

---

## Numbered Findings (Actionable Summary)

### English Article (`paper/article_charged_lattice_zeros.tex`)

- **Finding EN-1 (important) — Protocol bullet overgeneralizes controls across argument-principle rounds**
  - *Location:* `paper/article_charged_lattice_zeros.tex:387`
  - *Evidence:* Line 387 states *"argument-principle rounds: a planted zero whose count must be found, and the known zero at $k=1$"*. Code inspection shows `experiments/F40_beat_outofsample/E1/f40.py` covers $[11.1\,T_2, 16.1\,T_2]$ (does not contain $k=1$, and its passing $C2b$ control is in `f40_c2b.py`, not `f40.py planted`), while `experiments/F37_harmonic_localisation/E1/f37c.py` reuses the pilot `f37b.py` planted zero at $t = 4.53$ rather than running a planted zero at large $t$ (`PREREG3.md:9`).
  - *Proposed fix:* Split the bullet into per-round facts: pilot (`F37p`) ran both the planted zero at $t = 4.53$ and $k=1$; extension (`F37e`) checked $k=1$ and pilot consistency while reusing the pilot planted zero; out-of-sample (`F40`) ran the replaced rational planted control $C2b$ in `G13` (`f40_c2b.py`) with no $k=1$ overlap.

- **Finding EN-2 (important, pre-submission gate) — Human review, unread `$^\dagger$` references, and repository archive metadata**
  - *Location:* `paper/article_charged_lattice_zeros.tex:26,51,108,404,456,475,514`; `.zenodo.json`, `CITATION.cff`, `README.md`
  - *Evidence:* Correctly disclosed in `paper/RELEASE_CHECK.md` (no human proof check yet; 8 `$^\dagger$` references unread; `[version of reference to be fixed before submission]`; `.zenodo.json`/`CITATION.cff` still at `3.9.0`; `README.md` cites draft DOI `25485659`).
  - *Proposed fix:* Complete human reading of proofs and `$^\dagger$` references and mint/pin the final Zenodo release version before journal/arXiv submission.

- **Finding EN-3 (minor) — Small internal wording/sorting polishes**
  - *Location:* `paper/article_charged_lattice_zeros.tex:43,133,339,380,495–497`
  - *Evidence:* (a) Abstract line 43 writes $T_2 = 2\pi/\log 2$ without noting the rational approximation stated in Theorem 3 (line 146); (b) Theorem 2 (line 133) states `5\cdot 10^{-14}` while line 380 states `4\cdot 10^{-14}`; (c) bibliography lines 495–497 place `BG64` and `BST22` after `BST23` (out of alphabetical order); (d) CsCl/ZnS Mellin formulas (line 339) are referenced only by directory name rather than printed in an appendix.
  - *Proposed fix:* Harmonize `4\cdot 10^{-14}`/`5\cdot 10^{-14}`, alphabetize `BG64` and `BST22`, add "(rational approximation in Theorem 3)" in Abstract if desired, and optionally print the CsCl/ZnS Mellin identities in a short appendix.

### French Translation (`paper/article_charged_lattice_zeros_fr.tex`)

- **Finding FR-1 (important) — Stale pre-PR-#12 translation with 8 substantive divergences**
  - *Location:* `paper/article_charged_lattice_zeros_fr.tex:35–48, 128–132, 221, 328–339, 384, 435–501, 463, 476`
  - *Evidence:* Detailed in Task 5 above (wrong `c_2 \ge 0` in Thm 4(c), missing pole/residue at $s=0$ in Lemma 6, missing *How much evidence is this?* and F40 provenance caveat, missing all 7 T6 references, and citation of unpublished `version 3.15.0`).
  - *Proposed fix:* Re-synchronize `article_charged_lattice_zeros_fr.tex` section by section against `article_charged_lattice_zeros.tex` (`30704fa` + any EN-1/EN-3 edits) and regenerate its PDF.

### French Teaching Companion (`paper/cristaux_a_la_main_fr.tex` & `paper/cristaux_a_la_main_check.py`)

- **Finding COMP-1 (important) — False mathematical statement in Appendix A (Ex. 4.2 *Ajouter une couche*)**
  - *Location:* `paper/cristaux_a_la_main_fr.tex:464`
  - *Evidence:* Claims *"le terme $8\cdot 3^{-s}$ vaut $8/3 \ne 0$"* at $s = 1 + i k T_2$. Direct computation (`04_independent_review2_checks.log`) gives $8\cdot 3^{-(1+iT_2)} = -2.2956318 + 1.3569029\,i$, with modulus $|8\cdot 3^{-s}| = 8/3$.
  - *Proposed fix:* Replace *"vaut $8/3 \ne 0$"* by *"est de module $|8\cdot 3^{-s}| = 8/3 \ne 0$"*.

- **Finding COMP-2 (important) — Solution gap and missing hypotheses in Ex. 8.5 (`ex:thetatail`)**
  - *Location:* `paper/cristaux_a_la_main_fr.tex:384–388, 540–542`
  - *Evidence:* Solution skips the requested geometric bound for $\theta_2$, and uses exponents $\tau^{5/2}$ and $\tau$ (which require $\frac12 \le \Re c \le \frac52$ and the Taylor-coefficient factor $(\log\tau)^j/j! \le \tau$) without either hypothesis appearing in the exercise statement.
  - *Proposed fix:* Add $\frac12 \le \Re c \le \frac52$ (and either restrict to $j = 0$ or state the $j$-th Taylor coefficient explicitly) in the statement of `ex:thetatail`, and include the 2-line geometric-series derivation for $\theta_2(\tau)$ in Appendix A.

- **Finding COMP-3 (minor) — Wrong numerical rounding in Appendix A (`f(1.46)`)**
  - *Location:* `paper/cristaux_a_la_main_fr.tex:462`
  - *Evidence:* Prints `$f(1{,}46) \approx -0{,}02$`; exact value is `-0.0293162` (`04_independent_review2_checks.log`).
  - *Proposed fix:* Change `-0{,}02` to `-0{,}03` (or `-0{,}029`).

- **Finding COMP-4 (minor) — Unchecked numbers vs Abstract claim & comment numbering in `cristaux_a_la_main_check.py`**
  - *Location:* `paper/cristaux_a_la_main_fr.tex:41, 264, 313, 380–381, 462–463, 488, 534, 545`; `paper/cristaux_a_la_main_check.py`
  - *Evidence:* Six printed numbers (`f(1.45)`, `f(1.46)`, `\sigma^\ast`, `c^\ast`, `|Z(1.9+9.4i)|`, `6e^{-10\pi}`) are omitted from `cristaux_a_la_main_check.py`; script comments cite `Ex. 5.6`/`Ex. 6.4` instead of `5.5`/`6.6`; Mellin pole note at lines 380–381/534 omits the pole cancellation yielding $Z_{\mathrm{NaCl}}(0) = -1$.
  - *Proposed fix:* Add assertions for all six numbers in `cristaux_a_la_main_check.py`, align exercise numbers in comments, note $a(1)=-6<0$ in Ex. 5.5, and align the Mellin pole remark with EN Lemma 6.

---

## Files & Raw Logs in This Directory

- `01_check_mellin_lemma.log` — replay of `repro/check_mellin_lemma.py` (`rc=0`, `ALL OK`)
- `02_cristaux_a_la_main_check.log` — replay of `paper/cristaux_a_la_main_check.py` (`rc=0`)
- `03_f32_e2_exact_domx.log` — replay of `experiments/F32_dominance/E2_exact/domx.py` (`rc=0`, `27.10s`)
- `independent_review2_checks.py` — independent verification script (Arb + pure `mpmath`, zero producer evaluation code)
- `04_independent_review2_checks.log` — raw output of `independent_review2_checks.py` (`rc=0`)
- `SHA256SUMS` — SHA-256 digests of all files in this directory

---

*Vérification V2 (Seconde relecture inter-familles `AGY_RELECTURE_2`) réalisée par Antigravity / Gemini (Google) sur Linux devbox (4 vCPUs, 15 GiB RAM) le 2026-12-21, assistance IA déclarée. Aucun palier promu.*
