# F29 — result of the hold-out test (2026-12-19; producer Claude, Sonnet 5.5; not independently verified; tier X; no tier promoted)
Run at tag `prereg/F29` (`hold_output.txt`, `hold_*.json`, `analyse_output.txt`, started `start.txt`). Window t ∈ [150, 400], σ ∈ [1.55, 2.25]. Truncation error heuristic.

| Prediction (frozen) | Measure | Verdict |
|---|---|---|
| P0 control, nacl, rule A, mean distance < 0.10 | 18 zeros, mean 0.021 (KS p 1e-12) | **holds** (the scanner reproduces the octave of Harmonie 1) |
| P1 decisive, col: A < 0.15 and ≥ 0.03 better than B | A (T 9.065, offset ½): 0.126 (p 1e-7); B (T 5.719): 0.124 (p 2e-6); 33 zeros | **fails**: both periods fit equally (the decisive margin is not met); A is not preferred |
| P2 pent2, A < 0.15 | 59 zeros, A (T 9.065, offset ½): 0.131 (p 3e-9); B (T 3.904): 0.203; T₂ 0.369, T₃ 0.272 | **holds** (new five-state order, out of sample) |
| P3 no zero for tri3 and pent in t ∈ [150, 400], σ ≥ 1.55 | 0 and 0 | **holds** (with its window; pilot t < 150 also 0) |

Reading, nothing more. (1) The rule "t ≈ kT, T = 2π/log(n₂/n₁) of the first two shells, shifted by ½ for equal signs" is supported out of sample on two materials (nacl, pent2) and not discriminated on a third (col, where T₃ also fits). (2) The half-integer offset for equal signs rests on pent2 (and, post hoc, on the two diamond zeros of F22b) and is therefore the most interesting new point. (3) Existence is not predicted by the rule: tri3 and pent have opposite-sign or mixed first shells and no rebel zero in the window. Post hoc, exploratory: the two-shell toy of the Lean file has its zero line at σ₀ = log|a₂/a₁|/log(n₂/n₁): 1 (nacl), 1 (col), 2.1 (pent2), 0 (tri3), −2.1 (pent), but CsCl has σ₀ = −1 and does have zeros: this is not a rule.
Not done: certification of any new zero (Arb); the zeros of col/pent2 are float candidates. A cross-family verification is owed.

## Correction after the first-filter verification (`VERIFY.md`, accept_with_notes)
1. **Window.** `harm.py` accepted zeros with σ in [1.5, 2.6]; the frozen window is [1.55, 2.25]. In the frozen window: nacl 10 zeros, A mean 0.016 (P0 holds); col 29 zeros, A 0.121 vs B 0.108 (B better by 0.013: P1 still fails, A is not preferred); pent2 48 zeros, A 0.137 (p 2e-7) vs B 0.222 (P2 holds). No verdict changes. The tables above use the scanner's wider acceptance; the figures to quote are these.
2. `harm.py`'s docstring and its printed T implement rule B but call it "frozen rule"; rule A is in `analyse29.py` (the script is not edited after the tag). PREREG's "nacl has ≥ 20 zeros" was an estimate: 18 found (10 in the window). P3's absence is checked up to σ ≈ 2.3 only (pent2 has zeros at σ ≈ 2.33–2.4).
3. The concentration for col and pent2 (≈ 0.13 vs null 0.25) is much weaker than for nacl (0.02); the half-beat offset rests on pent2 alone (plus post hoc diamond).
