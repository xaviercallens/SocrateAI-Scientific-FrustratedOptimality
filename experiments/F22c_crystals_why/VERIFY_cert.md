# VERIFY_cert — first filter on F22c-cert (verifier: Claude Sonnet 5.5, same family as producer; no tier set or promoted)

**Verdict: accept_with_notes.** Both zeros are certified as claimed: the numbers reproduce exactly in a fresh clone, and an independent
mpmath route agrees to about 20 digits. However the written justification contains two false lemmas (the ZnS tail bound, and the
"Z³ majorant" M, which is not Z³). Neither changes the verdict (slack > 1e4), but PREREG_CERT §2 and the script are not correct as written.
First filter only.

## 1. Provenance — OK
- `git ls-remote origin refs/tags/prereg/F22c-cert` → 9895c884… (the preregistration commit, 23:20:23). That commit contains PREREG_CERT.md,
  E1/f22c_e1.py, E1/dry_output.txt only. E1/start.txt, e1_output.txt, e1_results.json first appear in 2ddfc24 (23:20:53). Order respected.
- Dry run: `--dry` exits after `G.require()`, before `certify`; it computes PI, C1–C4 only, no zero.
- Fresh clone at the tag (`verify_cert/clone_rerun_output.txt`, 12 s, rc 0): `diff` of out.json with E1/e1_results.json → **identical**.

## 2. Independent derivation — OK
(θ_k(τ), nome q=e^{-πτ}; θ3=Σq^{n²}, θ2=Σq^{(n+½)²}, θ4=Σ(−1)^n q^{n²}.)
- CsCl: 2Z³ gives |X|²=4|m|² → θ3(4t)³; (2Z+1)³ gives 4|m+½|² → θ2(4t)³. Θ=θ3(4t)³−θ2(4t)³.
- ZnS: 2D3 (X=2m, Σm even) → ½(θ3³+θ4³)(4t) via (1+(−1)^{Σm})/2. The coset (X=2(m+½), Σm even) → ½(θ2³ + (Σ(−1)^m q^{(m+½)²})³), and that
  alternating sum is 0 (m↔−1−m). Θ=½(θ3³+θ4³−θ2³)(4t).
- Transformation: θ3(4/t)=√(t/4)θ3(t/4), θ4(4/t)=√(t/4)θ2(t/4), θ2(4/t)=√(t/4)θ4(t/4). CsCl Θ(1/t)=(t/4)^{3/2}(θ3³−θ4³)(t/4); ZnS
  Θ(1/t)=(t/4)^{3/2}·½(θ3³+θ2³−θ4³)(t/4). Matches the script.
- Mellin: Λ(s)=∫_{t0}^∞ t^{s−1}(Θ−1)dt + ∫_{1/t0}^∞ u^{−s−1}Θ(1/u)du − t0^s/s (t0=1 gives the claimed formula). There is no extra pole term because
  Θ(t)=O(t^N) at 0 and Θ(1/u) decays exponentially (neutral crystals: the u^{3/2} leading term cancels), so only −1/s remains.
- Coefficients by brute force over |X_i|≤6 (`v_mp_out.txt`): CsCl (3,−8),(4,+6),(8,+12),(11,−24),(12,+8) (then (16,6),(19,−24),(20,24));
  ZnS (3,−4),(8,+12),(11,−12),(16,+6),(19,−12). **Match the handoff.**

## 3. Tail bound — FALSE for ZnS as stated
`verify_cert/tail.py`, `tail_out.txt` (mpmath, t=200):
- ZnS Θ(1/t) contains ½θ2(t/4)³ ≈ 4e^{−3πt/16} (θ2(τ)≈2e^{−πτ/4}), i.e. decay e^{−0.589t}, not e^{−πt/4}=e^{−0.785t}. The lemma
  "θ3³−θ4³ ≤ 15q" omits this term. At t=200: |Θ_ZnS(1/t)|=9.69e-49 against the claimed integrand bound 40t⁴e^{−πt/4}=3.87e-58. True tail
  ≈9.8e-49 (σ=−0.9) against the claimed TAIL 7.7e-58: **understated by ~1e9 for ZnS**. CsCl is fine (θ3³−θ4³≤15q holds; ratio ≪1).
- The Θ(t)−1 piece: also wrong as written (both crystals carry ∓θ2(4t)³≈∓8e^{−3πt}, not O(e^{−4πt})). Harmless (e^{−1885}).
- Effect: true ZnS tail ≈1e-48 against Rouché slack 7.8e-9. Mutant f1 (TAIL:=1e4·T⁴e^{−3πT/16}, ≥ true tail) → both zeros still certify
  (lhs 3e-13, rhs 7.8e-9). The conclusion stands; the proof text does not. Factors t^{σ−1}, t^{−σ−1+3/2} are fine for the quoted σ-range.
- Constants 40, 15/8, 10: not needed once the ZnS exponent is corrected; 7.5q and 15q (q≤0.1) are right for θ3³−1 and θ3³−θ4³.

## 4. Rouché step
- Remainder form |f(s)−f(c)−f′(c)(s−c)| ≤ M r²/(R(R−r)) with M ≥ sup over |s−c|≤R: valid because |c(X)|≤1, so |Z_crystal(s)|≤Z³(Re s)≤Z³(Re c−R),
  and Re c−R=1.56>3/2. errD=M e²/(R−e)³ is the right Cauchy bound for the central difference. The refined centre does not matter for validity
  (the certificate is for the refined centre). The handoff's rounded centres are 1.4e-8 and 1.8e-8 away, and RESULT.md says so.
- **Bug: the script's "z3" is not Z³.** `Theta("z3",t)=θ3(4t)³` (nome e^{−4πt}) but `ThetaInv("z3",t)=t^{3/2}θ3(t)³` (unscaled), and
  `lam −= 1/(3/2−s)` is subtracted although, for Re s>3/2, no pole term belongs with this ThetaInv (double count). The result is a hybrid.
  True Z³ (own formula, validated: Z³(3)=8.4019 vs direct 8.4018; `v_z3_out.txt`): Z³(1.56173)=**105.62**, Z³(1.65488)=**44.44**. Producer's M:
  135.3 (ZnS), 70.36 (CsCl). My re-implementation of the producer's hybrid gives 138.6 and 72.5 (2% off the Arb value; not chased). The producer's
  M values happen to exceed the true Z³, so the certificate is valid by luck, not by construction. With M=200 (f2) or even M=1 (m8) both still certify.

## 5. Independent recomputation (mpmath, 40 digits, own code `v_mp.py`, `v_mp2.py`)
- Madelung −√3·Z(½): CsCl 1.7626747730709883979, ZnS 1.6380550533887894238, identical at split points t0=1, 0.6, 1.7. This tests the
  transformation and the assembly.
- Newton on Z (t0=1 and 0.6) from the producer centres:
  - ZnS 1.761731613161768128977 + 12.30443946737519362582 i; producer 1.7617316131617681290 + 12.304439467375193626 i (20 digits).
  - CsCl 1.854884140749011857404 + 45.30971196384433754778 i (t0=1); t0=0.6: …857377, …754783 (quadrature-limited ~1e-20); producer
    1.8548841407490118574 + 45.309711963844337548 i. Agreement.
- A Dirichlet-series route was only a coarse sanity check (s=3, truncated at N≤36, 3e-4 off from truncation): inconclusive. The producer's
  C4 (cube 60, s=4) is the real direct control.

## 6. Mutants (`verify_cert/mutants/`: mk.py generates them from the tagged script; res_*.txt outputs)
| mutant | rc | outcome |
|---|---|---|
| m1 ZnS θ2 sign in Θ(t) | 2 | caught (C2,C3,C4) |
| m2 CsCl Θ(1/t) θ4→θ2 | 2 | caught (C1,C3,C4) |
| m3 TAIL ×1e-30 | 0 | **passes** (no control on the tail; certified anyway) |
| m4 M from the crystal (M≈0.5) | 0 | **passes** (no control on M) |
| m5 Madelung target +1e-6 | 2 | caught (C1) |
| m6 ZnS Θ(1/t) θ2 sign | 2 | caught |
| m7 CsCl Θ(t) Cl sign | 2 | caught |
| m8 M=1 | 0 | **passes** |
| f1 (not a mutant) corrected ZnS tail | 1 | both zeros certify; C5 then aborts on the `Re s` assertion in Lam (script fragility only) |
| f2 (not a mutant) M=200 | 0 | both certify |
The algebra is well guarded by C1–C4. Tail and M, the two places with wrong lemmas, have no control, and the verdict is insensitive to them.

## 7. RESULT.md
- "Certified by Rouché in Arb" is true as a computation but overstated as a proof: the ZnS tail lemma is false as written and M is not Z³.
  Both are repairable (addendum + rerun with the ZnS tail 1e4·T⁴e^{−3πT/16} and a correct Z³ majorant) and the repaired runs still certify.
- Controls text OK; C5 weak (producer admits it). The offset of the handoff's rounded centres is disclosed.
- Nothing promoted. Verifier is the same model family as the producer: a different-family check is advisable before B.
- Housekeeping: `verify_cert/__pycache__` was created by my imports and I could not delete it (deletion was blocked); remove it before committing.
