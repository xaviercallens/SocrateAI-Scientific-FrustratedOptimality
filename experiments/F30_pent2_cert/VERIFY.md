# F30 VERIFY (independent first-filter verifier, same model family as producer; 2026-12-19)
Verdict: **accept_with_notes** (proposed; tier is for Xav to set, not set here; same-family so cross-family check still advised).

## Checks
1. Prereg followed. `git diff prereg/F30 -- experiments/F30_pent2_cert/E1/f30_e1.py` is empty (0 lines); tag exists (eede6a7). Rouche parameters r=1e-8, e=1e-10, R=0.2, T=100 unchanged. e1_output.txt shows all controls pass, 4 zeros certified, C5 not certified. I did NOT re-run the 200 s script.
2. Independent recomputation (my own code, `/home/xavkal/.claude/jobs/ced75009/tmp/mine.py`, python-flint, 200 bits; Theta by direct truncated 1D cosine sums |n|<=12 (no theta3 call, so no flint convention risk), Phi by direct shifted Gaussian sums with a=(1,1,2), Lambda as in PREREG on [1,40] with tail beyond 40 neglected (~e^-125), Z = pi^s Lambda / Gamma):
   - Z(2.3609096841+3.8895047199i): |Z| = 1.3557e-11 +/- 1.3e-16 (small, consistent with the 8-digit centre).
   - Newton from there: 2.3609096840768 + 3.8895047199265 i, |Z| < 1e-24. Matches the RESULT centre (the 2.36091068... in the C5 line of e1_output is the centre shifted by 1e-6, as intended). Zero confirmed to 8+ digits.
   - Z(4) = -0.492444591449 (not compared to an independent lattice sum by me; script's C2 does that).
3. Mutant: shifting the centre by 1e-3 in real part gives |Z| = 3.846e-4 +/- 3e-10, versus the rhs of the criterion ~3.85e-9 (|F'|*r with |F'|=0.385, r=1e-8): lhs >= |F(c)| = 3.8e-4 >> rhs, so it fails the script's criterion by 5 orders. The script's own C5 (shift 1e-6) gives lhs 3.84868e-7 > rhs 3.84868e-9, not certified. I evaluated the criterion by hand from my values, I did not edit and run the script with a 1e-3 shift.
4. Tail bounds and majorant (read, not machine-checked).
   - Theta-1: |Theta-1| <= theta3(t)^3 - 1 since |c|<=1 and the v=0 term is 1; theta3^3-1 ~ 6q, <=7q for q<=e^-100pi. Integral of t^(s-1)*7e^{-pi t}, Re s<=4.5, is ~2.3 T^3.5 e^{-pi T} <= 10 T^4 e^{-pi T}. OK. Lower end Re s>=1.3 is covered since t^(Re s-1) <= t^3.5 for t>=1.
   - Phi: per-factor leading terms exponents 1/25,1/25,4/25 sum 6/25; next terms are smaller by factor e^{-pi u*0.2} at worst (b=2/5: 9/25 vs 4/25), so 1.1 prefactor is amply safe for u>=100; integral of u^{1/2-s}Phi with Re s>=1.3 (u^-0.8<=1) <= 1.1*25/(6 pi) e^{-6 pi T/25} = 1.46 e^{...} <= 1.5. OK.
   - Z^3 majorant: |Z_pent2(s)| <= sum |v|^{-2 Re s} = Z3(Re s) for Re s>1.5, decreasing in sigma, so M = Z3 at Re c - R is a valid sup over the disc; Z3 uses the z3 branch with the -1/(3/2-s) pole term, validated by C3 against a direct sum at s=4. Z is entire (neutral), so Cauchy estimates apply on the disc radius R. Remainder M r^2/(R(R-r)) and central-difference error M e^2/(R-e)^3 are the correct Cauchy bounds; the criterion lhs=|F|+rem+errD*r < (|D|-errD)*r is slightly conservative (errD counted twice). No error found of the F22c-cert kind.

## Defects
- None blocking.
- Minor (note): C5 negative control uses a 1e-6 shift only; a coarser mutant (1e-3) is not in the script (I covered it by hand above).
- Minor: `Theta` has a dead `if False` branch; harmless.
- Minor: tail is enclosed as +/-TAIL in re and im only for s in 1.3..4.5; the evaluation points are inside (Re s from 1.68 to 4.5 not exceeded; Z(4) control at 4).
- Wording: the claim "exactly one zero in disc 1e-8" is about the Newton-rounded centre; the zero lies within 1e-8 by Rouche (|F(c)|~1e-14 -> distance ~1e-13), fine.

## Not checked
Full re-run of f30_e1.py; independent Dirichlet series N=1e6 check at Re s=1.9; the other three zeros recomputed by me (only the first); interval rigour of Arb's integral beyond its own enclosure; the F29 alignment reading; first-zero or completeness claims (not claimed); Z3 control C3 re-derived.
