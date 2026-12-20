# Independent Cross-Family Verification Report (Second Pass) — F42 (`prereg/F42-a2`, commit `e3fe874`)

- **Verifier model family:** Google Gemini (Antigravity CLI, independent cross-family verifier; producer = Claude Opus 5.5)
- **Reviewed checkout:** `/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-f42-a2` at tag `prereg/F42-a2` (commit `e3fe874`, compared against `prereg/F42` commit `b02fa12`)
- **Dry-run certificate audited:** `/mnt/data/xdev-cache/v2-f42-a2/cert_cscl_2.400.json` (`30,398` leaves, `cscl`, $M = 13$, $N = 20000$, strip `[2.3975, 2.4025]`)
- **Verification scripts & raw outputs (all inside `verify_v2b/`):**
  - `verify_v2b/audit_partition_and_inputs.py` $\to$ `verify_v2b/audit_partition_and_inputs_output.txt`
  - `verify_v2b/baseline_modes_output.txt` (all 4 baseline modes `''`, `--sound`, `--plant`, `drop_leaf`)
  - `verify_v2b/explain_c5_c6_margins.py` $\to$ `verify_v2b/explain_c5_c6_margins_output.txt`
  - `verify_v2b/audit_existing_mutants.py` $\to$ `verify_v2b/audit_existing_mutants_output.txt`
  - `verify_v2b/audit_new_unsound_mutants.py` $\to$ `verify_v2b/audit_new_unsound_mutants_batch1_output.txt`

---

## Executive Summary

1. **All blocking TCB soundness defects and pass-1 rejection items from `V2_gemini/REPORT.md` are FIXED:**
   - **Torus cover & disjointness (`repro/torus_partition_check.py:14-31`, `experiments/F42_smooth_torus/E1/check_cert42.py:102-103`):** `is_partition(paths, d)` is a sound recursive proof that the certificate leaves are the exact leaves (without multiplicity) of a finite single-axis binary guillotine splitting tree of $[0, 2\pi]^d$. We tested **10 adversarial constructions** (including surgical 1-leaf sibling-axis and commuted-cousin swaps inside the real 30,398-leaf certificate preserving $\text{Kraft} = 1$ and prefix-freeness, plus all 5 prior single-box/false-strip exploits) and **1,931 randomized/perturbed trees** against an independent exact $(2^L)^3$ voxel-grid oracle: **0 false positives**. No untrusted certificate from `torus.rs` can bypass `C1` without partitioning $[0, 2\pi]^d$.
   - **Input validation, guard ordering, `nan`-free `C5`, and ball printing (`check_cert42.py:79-96, 139, 182`):** `3/2 < s1 < s2`, CLI modes, material header, `type(...) is int` checks (rejecting `bool`/`float`), `G.require()` before the leaf loop (`leaves: []` now exits `2` with `NO VERDICT` instead of `TypeError`), `absZ_upper` on zero-crossing balls, and outward-rounded Arb ball printing (`worst_lower_bound=[1.4259212e-7 +/- 4.61e-15]`) all work as claimed.
   - **Rewritten `C5`, new `C6`, and the 6-mutant gate (`check_cert42.py:141-172`, `E1/mutants.py:1-24`, `E1/run.sh:10-12`):** All 6 mutants in `mutants.py` (including pass-1 survivors `drop_quadratic_remainder` and `E_not_added_to_slack` / `E_zero`) are caught (`rc=2`), and `run.sh` aborts with `exit 2` before running any strip if any mutant survives or crashes. Furthermore, the rewritten `C5` is strong enough to catch even **partial** weakenings such as replacing `quad / 2` by `quad / 4` (`N3_quad_div_4`, `1` violation) and computing `var` with `h / 2` (`N4_var_with_h_div_2`, `10` violations).
   - **Zero silent changes to mathematics or defaults (`prereg/F42..prereg/F42-a2`):** `rust/` has `0` changed lines; `PREREG.md:1-33` (formulas, $M=13$, $N=20000$, pads `0.006`/`0.004`, cap `20,000,000`, all 19 claimed strips) is untouched byte-for-byte; and `check_cert42.py` produces identical `terms`, `slack`, `first_order`, `second_order`, and `worst_lower_bound` on both dry certificates (`30,398` and `23,688` leaves).

2. **Residual non-blocking notes (`accept_with_notes`) on control completeness (`--sound` / `mutants.py`):**
   - While the **actual checker code in `check_cert42.py` is mathematically sound**, two of our four executed new unsound mutants (`N2_halve_tail_formula` and `N7_nonsmooth_zeroed`) survive `--sound`:
     1. **`N7_nonsmooth_zeroed` (`check_cert42.py:135, 171`, `mutants.py:12`):** The 6th mutant in `mutants.py` (`nonsmooth_dropped`) deletes `slack += r` while keeping `NS += r` on the same line, so `C6`'s `decomp` check only verifies that `slack` accumulated the shadow variable `NS` — **not** that `NS` itself is positive or bounds the non-smooth shells. Mutating `r = arb(0); slack += r; NS += r` drops all `6,141` non-smooth shells (**91.53% of `slack`**, lowering `slack` from `0.0614880` to `0.00520969`) and passes `--sound` (`rc=0`, `slack_decomposition: True`).
     2. **`N2_halve_tail_formula` (`check_cert42.py:44, 121, 171`):** `C2` compares the infinite $\mathbb{Z}^3$ tail `tail(2.2, 20000) = 0.00907472` only against the first octave $20000 < n \le 40000$ (`0.00336641`, i.e. `37.10%` of the tail), and `C6`'s `decomp` calls the same `tail(S1, N)` function. Replacing `4 * arb.pi()` with `2 * arb.pi()` in `tail()` halves the tail bound (`0.00453736 > 0.00336641`) and passes both `C2` and `C6` (`--sound` `rc=0`).
   - Additionally, `mutants.py` tests mutants only against the valid dry certificate, so bypassing `is_partition` (`partition = True` at `check_cert42.py:102`) would not be caught unless `--sound` or `run.sh` also runs `torus_partition_check.py --selftest` (or a negative `C1` assertion `not is_partition([[0], [2]], d)`).

---

## 1. Audit of `repro/torus_partition_check.py` (`is_partition`)

### 1.1 Mathematical Soundness Proof (Coverage and Pairwise Interior Disjointness)
For integer $d \ge 1$ and finite list/tuple `paths` of finite lists/tuples:
1. Lines `15-19` reject any non-`int` symbol (`type(e) is not int` rejects `bool`, `float`, `str`, `None` before `sorted()`), sort all paths as tuples, reject out-of-range symbols (`not 0 <= e < 2 * d`), and line `31` rejects empty `paths` (`len(paths) > 0`).
2. By structural induction on `rec(lo, hi, depth)` (`repro/torus_partition_check.py:21-30`), where `0 <= lo < hi <= len(paths)` and all `paths[lo:hi]` share prefix $P$ of length `depth` representing closed dyadic box $B(P) \subset [0, 2\pi]^d$:
   - **Base case (`hi - lo == 1 and len(paths[lo]) == depth`):** Single leaf equal to $P$; covers $B(P)$ with 1 box.
   - **Prefix/duplicate exclusion (`line 23`):** If `hi - lo > 1` (or `len(paths[lo]) > depth`), `any(len(paths[i]) == depth for i in range(lo, hi))` rejects both duplicate leaves ($P, P$) and ancestor-descendant pairs ($P, P \mathbin{\Vert} (\dots)$). Hence every path in `paths[lo:hi]` has length $\ge \text{depth} + 1$.
   - **Single-axis binary split (`lines 25-30`):** Because `paths[lo:hi]` is sorted lexicographically and shares prefix $P$, `paths[i][depth]` is non-decreasing. Setting `j = paths[lo][depth] // 2` ($0 \le j < d$), lines `27-29` enforce `lo < mid < hi`, `paths[i][depth] == 2*j` for all $i \in [\text{lo}, \text{mid})$, and `paths[i][depth] == 2*j + 1` for all $i \in [\text{mid}, \text{hi})$. Thus the two sub-ranges have prefixes $P \mathbin{\Vert} (2j)$ and $P \mathbin{\Vert} (2j+1)$, whose boxes bisect $B(P)$ along axis $j$ into lower and upper halves with disjoint open interiors and closed union $B(P)$. Since subsequent splits in `check_cert42.py:47-52` (`leaf_geometry`) only shrink coordinate intervals within each half, open leaf boxes across $[\text{lo}, \text{mid})$ and $[\text{mid}, \text{hi})$ remain strictly disjoint along axis $j$, and by induction their closed union equals $B(()) = [0, 2\pi]^d$.

### 1.2 Ten Adversarial Constructions & Randomized Voxel-Grid Fuzzing
Executed in `verify_v2b/audit_partition_and_inputs.py` (raw output: `verify_v2b/audit_partition_and_inputs_output.txt`):

| Adversarial Construction | Description / Attack Vector | Kraft / Prefix-Free? | True Coverage / Max Mult | `is_partition` | `check_cert42.py` |
|---|---|---|---|---|---|
| **Adv-1** (`exploit_depth9_512leaves.json`) | 512 commuting interleavings of 1 depth-9 box `[1,3,1,3,0,3,1,3,9]` | Kraft $= 1$, PF $=$ True | $1/512$ ($0.195\%$), $512\times$ | `False` (`rc=1`) | `C1: FAIL`, `NO VERDICT` (`rc=2`) |
| **Adv-1b** (`exploit_depth13_false_strip_2.010.json`) | 8,192 commuting paths of 1 box on false strip `[2.005, 2.015]` | Kraft $= 1$, PF $=$ True | $1/8192$, $8192\times$ | `False` (`rc=1`) | `C1: FAIL`, `NO VERDICT` (`rc=2`) |
| **Adv-2** (`cross_axis_root`) | `[[0], [2]]` (axes 0 and 1 at root) | Kraft $= 1$, PF $=$ True | $75\%$ covered, $2\times$ overlap | `False` | Rejected |
| **Adv-3** (`depth2_cross_axis`) | `[[0,2],[0,4],[1,3],[1,5]]` (valid root `{0,1}`, mixed axes at depth 1) | Kraft $= 1$, PF $=$ True | $75\%$ covered, $2\times$ overlap | `False` | Rejected |
| **Adv-4** (`commuted_dup_box`) | `[[0,2,4],[0,2,5],[0,3,4],[0,4,3],[1,2],[1,3]]` (`[0,3,4]` and `[0,4,3]` = same geometric box) | Kraft $= 1$, PF $=$ True | $87.5\%$ covered, $2\times$ overlap | `False` | Rejected |
| **Adv-5a/5b** (`same_axis_duplicates`) | `[[0,0],[0,0],[1]]` (Kraft $=1$) and `[[0,0],[0,0],[0,1],[1]]` (Kraft $=5/4$) | Axis 0 only; duplicate leaf | $75\%$ / $100\%$, $2\times$ overlap | `False` / `False` | Rejected |
| **Adv-6** (`ancestor_descendant`) | `[[0],[0,0],[1,0]]` (both root sides `{0,1}` present, Kraft $=1$) | Kraft $= 1$, PF $=$ False | $75\%$ covered, $2\times$ overlap | `False` | Rejected |
| **Adv-7** (`30398leaf_sibling_swap`) | Real 30,398-leaf dry cert with 1 deep sibling `(..., 2j+1)` changed to `(..., 2k+1)` | Kraft $= 1$, PF $=$ True | Missing $2^{-|\ell|}$ of $\mathbb{T}^6$ | `False` | `C1: FAIL`, `NO VERDICT` (`rc=2`) |
| **Adv-8** (`30398leaf_commuted_cousin`) | Real 30,398-leaf dry cert with 1 cousin $P\mathbin{\Vert}(2j_1+1, 2j_2)$ replaced by $P\mathbin{\Vert}(2j_2, 2j_1)$ (duplicates $P\mathbin{\Vert}(2j_1, 2j_2)$) | Kraft $= 1$, PF $=$ True | Missing $2^{-|\ell|}$ of $\mathbb{T}^6$, $2\times$ overlap | `False` | `C1: FAIL`, `NO VERDICT` (`rc=2`) |
| **Adv-9** (`type_and_range_confusion`) | `[[False],[True]]`, `[[0.0],[1.0]]`, `[[-2],[-1]]`, `[[12],[13]]` ($d=6$), `[["0"],["1"]]`, `[]`, one-shot generator | Type/range/iterator edge cases | Invalid | All `False` | Rejected |
| **Adv-10** (`standalone_param_hygiene`) | Standalone `is_partition([[]], d=0/-5/None)`, `is_partition([[0],[1]], d=True/1.5)`, `leaves=[""]` | Missing `type(d) is int and d >= 1` & `type(p) is list` guards | `[""]` $\to$ `[()]` covers $100\%$ of $[0,2\pi]^6$ (`1\times`) | Returns `True` standalone | `check_cert42.py` rejects bad `dim` (`C0`, `rc=2`) and fails `STRIP_CERTIFIED` (`rc=2`) on `[""]` |

- **Randomized voxel-grid fuzzing (`d = 3`, `audit_partition_and_inputs_output.txt:48-50`):** Across `1,000` random valid adaptive guillotine trees (`0` false negatives) and `931` adversarially perturbed trees compared against brute-force $(2^L)^3$ voxel counting (`120` commuted non-guillotine true covers conservatively rejected), **`FALSE_POSITIVES = 0`**.

---

## 2. Audit of `experiments/F42_smooth_torus/E1/check_cert42.py`

1. **Rewritten `C5_bounds_below_point_values` (`check_cert42.py:77-81, 141-161`) — SOUND AND EFFECTIVE:**
   - `absZ_upper(re, im)` (`line 81`) computes `(re.abs_upper() ** 2 + im.abs_upper() ** 2).sqrt()`. Because `.abs_upper()` returns a non-negative zero-radius `arb`, the sum of squares has `.lower() >= 0` even when `re` and `im` both straddle `0` (verified on `re = im = [+/- 1.01e-20]`: old `(re*re + im*im).sqrt()` is `nan`, whereas `absZ_upper` returns `[1.414213566e-20 +/- 3.94e-48]`; `explain_c5_c6_margins_output.txt:2-5`).
   - In `python-flint`, `lb1.lower() > v` holds iff `lb1.lower() > v.upper()`, so line `159` counts only **certain** soundness violations.
   - `leaf_geometry(l, d, extra=10)` (`line 146`) guarantees `hn[j] >= 2^10 = 1024` regardless of tree depth, so `hn[j] >> 10 >= 1` (`line 156`) never underflows to `0`.
   - Across all `70` boxes $\times 27$ points $= 1,890$ evaluations on `cert_cscl_2.400.json` (`explain_c5_c6_margins_output.txt:19-27`): baseline `lb1` has `0/1890` violations (`max(lb1.lower - v.upper) = -1.935234e-2`) and baseline `lb2` has `0/1890` violations (`max(lb2.lower - v.upper) = -5.839507e-4`).

2. **New `C6_strip_term_bounds_sigma_variation` (`check_cert42.py:127-135, 163-172`) — FIXES `E`, LEAVES SHADOW-`NS` GAP:**
   - Evaluates $Z_S(\sigma_m, x)$, $Z_S(s_1, x)$, and $Z_S(s_2, x)$ at 40 random dyadic points $x \in [0, 2\pi]^6$ and verifies `absZ_upper(diff_re, diff_im).lower() <= E_term.upper()`, `E_term.lower() > 0`, and `decomp = (slack - (NS + tail(S1, N) + E_term)).contains(0)`.
   -Wait — subtle conservative check on line `169`: `absZ_upper(...).lower() > E_term.upper()` compares an upper bound on $|Z_S(s_{1,2}, x) - Z_S(s_m, x)|$ (whose radius at 96-bit precision for a point `hn = [0]*d` is $\sim 10^{-27}$) against `E_term.upper()` (`0.00420380`). On the 40 sampled points, $\max |\Delta Z_S| = 0.00291230$ (`69.28%` of `E_term`), which catches `E = 0`, `HW / 4` (`0.00105095`), and `HW / 2` (`0.00210190`) (`explain_c5_c6_margins_output.txt:29-35`).
   - **Residual gap (`check_cert42.py:135, 171`):** `NS` is accumulated on line `135` (`r = abs(a[n]) * arb(n) ** (-S1); slack += r; NS += r`) and has neither an `NS.lower() > 0` check nor a point-evaluation check against non-smooth shells (`|Z_{\le N}(s_1, x) - Z_S(s_1, x)| \le NS`). Any bug in `r` affects `slack` and `NS` identically, leaving `decomp == True` (demonstrated by `N7_nonsmooth_zeroed` below).

3. **Input Validation, `C0`, `G.require()`, and Ball Printing (`check_cert42.py:83-96, 139, 182`) — FIXED:**
   - Verified across 21 negative CLI and header test cases (`audit_partition_and_inputs_output.txt:52-73`): reversed strip `2.4025 2.3975`, equal strip `2.4000 2.4000`, `s1 = 1.5`, `s1 = 1.49`, unknown flag `--drop_leaf`, bad arg counts, unknown material `nacl`, mismatched material `zns` on `cscl`, and JSON type mutations (`M=13.0`, `M=True`, `N=20000.0`, `N=True`, `dim=6.0`, `smooth=1`, `o2=1`, missing `material`, `leaves=[]`, `N=0`) **all exit cleanly with `rc=2` (`NO VERDICT`) before the leaf loop**.
   - Minor edge case (`check_cert42.py:92, 98`): `C0` does not check `N >= 1` or `type(cert.get("leaves")) is list` (`N=-1` or `leaves=[0, 1]` raises `TypeError` with `rc=1` instead of `rc=2`; fails closed).
   - Line `182` prints `worst_lower_bound=[1.4259212e-7 +/- 4.61e-15]` (rigorous outward-rounded Arb ball, fixing LL-16 D1 float rounding).

---

## 3. Audit of `E1/mutants.py`, `E1/run.sh` Gate, and New Unsound Mutants

### 3.1 Existing Six Mutants (`E1/mutants.py:6-13`) and `E1/run.sh:10-12`
- **Gate logic (`E1/run.sh:10-12`, `E1/mutants.py:18-24`):** `run.sh` executes `mutants.py` before searching or checking any strip and exits `2` (`MUTANT GATE FAILED: not running any strip`) on failure. `mutants.py:18-19` requires `p.returncode != 0 and fails` (`": FAIL"` in stdout), so an accidental `SyntaxError`/`ImportError` (`rc=1`, no `: FAIL`) is properly rejected rather than counted as caught.
- **Re-run results (`verify_v2b/audit_existing_mutants_output.txt`) — are they caught for the right reason?**
  1. `drop_quadratic_remainder` (`rc=2`, `C5: FAIL`, `61/1890` violations: `3` on cert leaves, `58` on 3-scale random boxes; `15` adv corner, `41` random corners, `5` interior) — **YES, right reason.**
  2. `plus_linear_term` (`rc=2`, `C5: FAIL`, `648/1890` violations) — **YES, right reason.**
  3. `drop_first_order_variation` (`rc=2`, `C5: FAIL`, `1,005/1890` violations) — **YES, right reason.**
  4. `E_not_added_to_slack` (`rc=2`, `C6: FAIL`, `slack_decomposition: False`) — **YES, right reason (assembly check).**
  5. `E_zero` (`rc=2`, `C6: FAIL`, `violations: 80, E: '0', slack_decomposition: True`) — **YES, right reason.**
  6. `nonsmooth_dropped` (`rc=2`, `C6: FAIL`, `violations: 0, slack_decomposition: False`) — **PARTIAL (bookkeeping only):** catches omitting `slack += r` when `NS += r` remains on line `135`, but does not validate `NS` itself (`N7` below).

### 3.2 Four Executed New Unsound Mutants on `cert_cscl_2.400.json` `[2.3975, 2.4025]`
Executed in `verify_v2b/audit_new_unsound_mutants.py --batch 1` (`verify_v2b/audit_new_unsound_mutants_batch1_output.txt`) across both `mode=''` and `mode='--sound'`:

| New Unsound Mutant | Code Mutation (`check_cert42.py`) | `mode=''` Result | `mode='--sound'` Result | Verdict |
|---|---|---|---|---|
| **`N2_halve_tail_formula`** | L44: `4 * arb.pi()` $\to$ `2 * arb.pi()` in `tail(s, N)` (halves $\mathbb{Z}^3$ tail) | `rc=0`, `certified=True`, `slack=[0.0609851 +/- 2.00e-8]`, `worst=[8.9358708e-7 +/- 4.08e-15]` | `rc=0`, `C2: pass [0.0045373612]`, `C5: pass`, `C6: pass (decomp=True)` | **SURVIVES** |
| **`N3_quad_div_4`** | L76: `- quad / 2` $\to$ `- quad / 4` (halves 2nd-order Taylor remainder) | `rc=0`, `certified=True`, `slack=[0.0614880 +/- 2.57e-8]`, `worst=[1.4259212e-7 +/- 4.61e-15]` | `rc=2`, `C5: FAIL {'boxes': 70, 'violations': 1}` (`+1.576e-3` overshoot) | **CAUGHT (`C5`)** |
| **`N4_var_with_h_div_2`** | L62: `var += wabs[i] * (khp / 2)` (`var` computed with $h/2$) | `rc=0`, `certified=True`, `first_order=30398`, `worst=[0.028608694 +/- 4.94e-10]` | `rc=2`, `C5: FAIL {'boxes': 70, 'violations': 10}` (`+8.268e-2` overshoot) | **CAUGHT (`C5`)** |
| **`N7_nonsmooth_zeroed`** | L135: `r = arb(0); slack += r; NS += r` (drops all 6,141 non-smooth shells = `91.53%` of `slack`) | `rc=0`, `certified=True`, `slack=[0.00520969 +/- 3.37e-9]`, `worst=[0.0040818633 +/- 4.38e-11]` | `rc=0`, `C2: pass`, `C5: pass`, `C6: pass (decomp=True)` | **SURVIVES** |

- **Additional mutant probes quantified in `verify_v2b/explain_c5_c6_margins_output.txt`:**
  - `phi`-dependent bug (`u_r * dre[j] - u_i * dim[j]` at L75, projecting $\nabla Z_S$ onto $e^{+i\phi}$ instead of $e^{-i\phi}$): **caught by `C5`** (`6/1890` violations, max overshoot `+3.920104e-3`).
  - Strip term $E$ with `HW / 4` (or `HW / 2`) at L132: **caught by `C6`** (`max |Z_S(s_{1,2}, x) - Z_S(s_m, x)| = 0.00291230 > 0.00210190 > 0.00105095`).
  - Dropping `tail(S1, N)` from `slack` initialization (`slack = arb(0)` at L127 while keeping `tail()` intact): **caught by `C6`** (`decomp = (-tail(S1, N)).contains(0) == False`).
  - Bypassing partition check (`partition = True` at L102): **survives `--sound` and `mutants.py`** because `mutants.py` runs only on the valid dry certificate and neither `check_cert42.py` nor `run.sh` runs `torus_partition_check.py --selftest` or a negative `C1` assertion.

---

## 4. Diff Audit (`git diff prereg/F42 prereg/F42-a2 -- experiments/F42_smooth_torus repro`)

- **No silent change to mathematics, precision, parameters, or defaults:**
  - `rust/`: `0` lines changed.
  - `experiments/F42_smooth_torus/PREREG.md:1-33`: byte-for-byte identical to `prereg/F42` (formulas $B_1, B_2, E, T, \text{slack}$; `cscl` $M=13, N=20000$, pad `0.006`, 11 strips `[2.310, 2.315]..[2.360, 2.365]`; `zns` $M=13, N=20000$, pad `0.004`, 8 strips `[2.170, 2.175]..[2.205, 2.210]`; cap `20,000,000`; gapless half-plane rule); lines `34-45` append Addenda 1 and 2 transparently. No claimed strip has been searched or checked.
  - `experiments/F42_smooth_torus/E1/check_cert42.py`: `ctx.prec = 200` (`PI`) and `ctx.prec = 96` (work), `exact_coefs`, `primes`, `tail`, `leaf_geometry`, `evaluate`, and `slack` match `prereg/F42` bit-for-bit (`terms=528, slack=[0.0614880 +/- 2.57e-8], first_order=25560, second_order=4838` on `[2.3975, 2.4025]`; `terms=528, slack=[0.0608451 +/- 4.83e-8], first_order=18530, second_order=5158` on `[2.400, 2.405]`).
  - `experiments/F42_smooth_torus/E1/run.sh:7,10-12`: changes only the `dry` output path (`e2e` $\to$ `e2e_a2`, preserving the pre-addendum dry log) and prepends the `mutants.py` gate on the $\sigma = 2.40$ dry certificate (`pad = 0.012` fallback regeneration is solely for $\sigma = 2.40$, matching the original 30,398-leaf dry cert; all claimed strips at lines `20-21` remain `0.006` and `0.004`).

---

## Findings and Notes (`file:line`)

- **[NOTE / Control Gap on Non-Smooth Remainder] `experiments/F42_smooth_torus/E1/check_cert42.py:135,171` and `experiments/F42_smooth_torus/E1/mutants.py:12`:** `NS` is accumulated alongside `slack` (`r = abs(a[n]) * arb(n) ** (-S1); slack += r; NS += r`) and checked only via `(slack - (NS + tail(S1, N) + E_term)).contains(0)`, without checking `NS.lower() > 0` or point-testing $|Z_{\le N}(s_1, x) - Z_S(s_1, x)| \le \text{NS}$. Zeroing `r` (`N7_nonsmooth_zeroed`, dropping `91.53%` of `slack`) survives `--sound` (`rc=0`). *(Non-blocking: line `135` in the frozen checker is verified exact against 50-digit `mpmath`, `NS = 0.05627833227`.)*
- **[NOTE / Control Sensitivity on Tail Constant] `experiments/F42_smooth_torus/E1/check_cert42.py:44,121,171`:** `C2` compares `tail(2.2, N)` (`0.00907472`) only against the single octave $N < n \le 2N$ (`0.00336641`, `37.10%` of the tail), and `C6` calls the same `tail(S1, N)` function, so halving `tail()` (`N2_halve_tail_formula`, `2 * arb.pi()`) survives `--sound` (`rc=0`). *(Non-blocking: line `44` in the frozen checker is `4 * arb.pi()`, mathematically verified.)*
- **[NOTE / Missing Negative Partition Self-Test in Gate] `experiments/F42_smooth_torus/E1/check_cert42.py:102`, `experiments/F42_smooth_torus/E1/mutants.py:6-13`, `experiments/F42_smooth_torus/E1/run.sh:12`:** Because `mutants.py` runs only on a valid partition certificate and `run.sh` does not run `torus_partition_check.py --selftest`, mutating `partition = is_partition(leaves, d)` to `partition = True` would survive `mutants.py`. *(Non-blocking: line `102` calls `is_partition(leaves, d)`, verified against 10 adversarial constructions and 1,931 fuzzed trees.)*
- **[MINOR / Standalone & Header Guard Hygiene] `repro/torus_partition_check.py:14-19`, `experiments/F42_smooth_torus/E1/check_cert42.py:92,98`, `experiments/F42_smooth_torus/E1/run.sh:4`, `experiments/F42_smooth_torus/E1/chain_after_F40.sh:3`:** Standalone `is_partition` does not guard `type(d) is int and d >= 1` or `type(p) in (list, tuple)` (`is_partition([[]], d=-5)` and `is_partition([[0],[1]], d=True)` return `True` standalone, blocked inside `check_cert42.py:92-93`); `C0` in `check_cert42.py:92,98` does not check `N >= 1` or `type(cert.get("leaves")) is list` (`N=-1` or `leaves=[0,1]` exits `1` via `TypeError` instead of `2`); and `run.sh:4` / `chain_after_F40.sh:3` hardcode `$HOME/SocrateAI-Scientific-FrustratedOptimality`.

accept_with_notes
