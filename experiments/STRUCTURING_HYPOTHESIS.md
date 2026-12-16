# Structuring hypothesis: at large scale, the physics becomes pure geometry

Adopted by the owner on 2026-12-15 as the structuring hypothesis of the programme. This file states it and the
conjectures that follow from it, with their status and their proof strategy. Every status is taken from a file of
the repository, with that file named; a status marked "pending" has no independent verifier yet. Tiers: [C] proof
by hand, [B] certified (Arb or outward-rounded intervals), [L] cited, [X] floating point. No novelty is claimed:
see experiments/LIT_REVIEW_2026-12.

## Notation
- L is a 3D lattice (later of dimension d) of covolume one, and L* is its dual.
- N(L) is the minimal squared norm of L.
- The two-scale potential is f_{a,u}(r^2) = e^{-pi a r^2} + u a^{-3/2} e^{-pi r^2/a}. The case u = 1 is the
  self-dual f_a.
- By Poisson summation, up to a constant, the lattice energy is V_{a,u}(L) = (theta_L(a) - 1) + u (theta_{L*}(a) - 1).

## SH (structuring hypothesis: the tropical limit)
As the scale a grows, -(1/(pi a)) log V_{a,u}(L) converges to min(N(L), N(L*) - s), with s = log(u)/(pi a).
The first term sees only the nearest neighbours of L; the second sees only those of the dual L*.
So the ground-state problem becomes a two-objective geometry problem: push apart the nearest neighbours of L and
those of L* at the same time.
- FCC is the best lattice for the first objective alone (it is the densest lattice).
- BCC is the best lattice for the second objective alone (its dual is FCC).
- The self-dual case is the balanced trade-off.

Status. The pointwise limit is elementary. A form uniform on compact sets of lattices, with explicit error terms
(kissing numbers and tails), is proved inside F12-H4 (lemmas 1-8, [C]; verified). The rate is slow:
F12-H1 measured a relative correction of Gamma/(pi a) with Gamma = 31.556 (closed form, post hoc).

## Conjectures, from the core outwards

### C1. Max-min geometry (the balanced point)
Statement. max over L of min(N(L), N(L*)) = (1 + sqrt2)/2, attained only at mcc (the isodual BCT lattice with
c/a = 2^{1/4}). Near mcc the maximum is a strict cone, not a smooth summit.
Status. Theorem A of F12-H1 [B]: hand lemmas plus an Arb branch and bound with an exact local lemma in Q(sqrt2).
The cone is certified in all 5 directions. VERIFIED (F12/H1/VERIFY.md, accept_with_notes; a second, independent Arb certificate chain closes as well). The same statement is
also a corollary of F12-H4.
Literature to check before any claim. Conway-Sloane 1994 (mcc is the densest isodual lattice, which is a weaker
statement because it ranges over isodual lattices only); Berge-Martinet (dual-extreme lattices and the invariant
built from the product N(L) N(L*)).

### C2. The Pareto front is the Bain arc
Statement. The lattices that are Pareto-optimal for the pair (N(L), N(L*)) are exactly the BCT lattices with c/a
between 1 (BCC) and sqrt2 (FCC).
Status. Open. Evidence [X]: 0 counterexamples among 1.2e6 random lattices plus local ascents, at 19 trade-off
values (F12-H1, section 4). A partial certification exists [B].
UPDATE 2026-12-15: PROVED [B+C, Gauss Tier L] by F13-T3, verified accept_with_notes (F13_conjectures/T3/RESULT.md,
VERIFY.md). Notes: local lemma differs from the prereg (U-lemma + Lemma W); localisation independently re-proved on a
4% sample only; not formalised.
Proof strategy. In a Minkowski-reduced basis, N(L) = g11 and N(L*) is a minimum of finitely many quadratic forms of
the adjugate matrix. C2 is therefore a piecewise-polynomial problem. Reuse the H1 branch and bound with the
weighted objective min(N, N* - s), one value of s at a time, then make it uniform in s by treating s as an interval
variable.

### C3. The large-scale ground state (from geometry back to physics)
Statement (sharp form). For every a > a_c = 10.7445..., mcc is the unique lattice ground state of f_a (and, by
duality, for every a < 1/a_c).
Status.
- Proved for a >= 24 (F12-H4, [C]+[B]+[B*]; VERIFIED accept_with_notes. Notes: the far zone uses float64 intervals in Rust with no unit test, and only 1.9% of its leaves were re-checked in Arb).
- Proved at the single point a = 16 (F11-C, [B], verified).
- Below a_c the statement is false: FCC and BCC win there (F9-H2 Theorem B, [B]).
- UPDATE 2026-12-15 (F13-T1, VERIFIED accept_with_notes): proved for every a >= 10.79296875 [C+B+B*]; the a-interval
  certificates are float64 intervals in Rust, Arb-audited on samples only.
- UPDATE 2026-12-16 (F15-W, VERIFIED accept_with_notes): the window (a_c, 10.79296875] is closed. C3-sharp now holds
  for every a > a_c (and a < 1/a_c), among lattices; nothing at a = a_c. Tiers: [C] lemmas (new Lemma W2s, checked by the
  verifier), [B] near zones and basins, [B*] for the window branch and bound W3 (float64, Arb-sampled only).
  F15-H re-certified every leaf of the F13-T1 a-interval runs and of the F12-H4 far zone in Arb: those parts are now [B].
- Open: Arb re-certification of W3; a statement at a = a_c (coexistence); Lean.
Proof strategy. Close the window (a_c + eps, 24) with the F11 Rust certifier, with the scale a as a sixth interval
variable (the energy is monotone in each Gaussian scale term, which gives easy enclosures in a). Near a_c the gap
vanishes, so the realistic target is [a_c + 0.05, 24], together with a separate local argument at a_c. A full proof
for all a > a_c would make C3 a two-sided sharp theorem: the ground state changes exactly at a_c.

### C4. Breaking the symmetry: sliding along the front
Statement. For f_{a,u}, the ground state is the point of the Pareto front (C2) selected by the balance
N(L*) - N(L) = log(u)/(pi a - Gamma), up to a correction o(1/a). This gives the continuous BCT family found in
F11-E. The window of u in which BCT wins widens with a and tends to all u > 0.
Status. [X], found after seeing the data (F12-H1 (c), post hoc): it matches the 28 phases to 0.0011 in c/a at a = 40.
The preregistered form, without Gamma and with the opposite sign, was killed. C4 is a new conjecture, to be
preregistered before any test.
UPDATE 2026-12-16 (F16-C4, VERIFIED accept_with_notes): the frozen rule (Gamma unrefit) was tested on 16 NEW
(a, u) pairs outside the original 28-phase dataset (a in [13, 90], both u > 1 and u < 1). Max relative error in
c/a was 0.000134, far below the preregistered kill threshold of 0.01. Independently re-derived and re-solved
with different seeds; confirmed with 0/66 overlap with the original dataset. Tier [X] only: this is a genuine
out-of-sample pass, not a certification. C4 now stands on stronger footing but is still not proved.

### C5. Landau picture, corrected by the cone
Statement. Duality is an exact Ising Z2 symmetry, and h = -tanh(log(u)/2) is its conjugate field (F12-H2 Lemma 1,
[C]). On the Bain path there is no tricritical point: every transition FCC -> BCT -> BCC is first order, because the
third derivative at FCC never vanishes on the stability line (F12-H2, [B], verified accept_with_notes).
Owner's original intuition (a tricritical point) was tested and refuted; the refutation is the result.
New conjecture C5'. The first-order character is forced by SH: a tropical limit with a conical maximum (C1) cannot
produce a continuous transition. Strategy: show that the Landau expansion on the Bain path inherits a nonzero cubic
term from the cone at large a, uniformly in a >= a_c.

### C6. All dimensions: the frustration index and the max-min lattice
Statement. In dimension d, the large-scale ground state of the self-dual two-scale Gaussian is the lattice that
maximises min(N(L), N(L*)); call it the max-min lattice M_d. The scale frustration Phi_d is zero exactly when M_d is
at the same time the densest lattice. That is the case when the densest lattice is similar to its dual: d = 2
(hexagonal), d = 8 (E8), d = 24 (Leech), and d = 4 if D4 is universally optimal. Predictions:
- d = 3: M_3 = mcc (C1).
- d = 5, 6, 7: M_d is a lattice that is neither the densest lattice nor its dual (to be found).
This would unify the obstruction theorem of the paper (Theorem obstruction, Corollary dims) with SH. It would also
link conjecture conj:mcc (mcc is the minimax lattice of Phi_3) to C1.
Status. Open. First test (cheap): a max-min search in d = 4 and d = 5 with the Rust multistart, then comparison
with the isodual and dual-extreme lattices of Conway-Sloane and Berge-Martinet.
UPDATE 2026-12-15 (F13-T2, VERIFIED accept_with_notes): d = 4: M_4 = D4, unique [C+L, Korkine-Zolotarev cited].
d = 5: max min(N, N*) >= 7/5 > 4^{1/5}, so D5 and D5* are excluded exactly [B+C]; Bavard's isodual Lambda_5 (7/5) is a
certified strict local maximum; global maximality [X] only; known bound gives max <= sqrt2 (Berge-Martinet constant,
secondary source only). Physics: lattice ground state at a = 40 and 80 is D4 / Lambda_5 [X]. The d = 5 prediction
(neither the densest lattice nor its dual) holds.
UPDATE 2026-12-16 (F15-D, VERIFIED accept_with_notes): gap 7/5 <= M_5 <= sqrt2 still open. New: own exact proof of
N(L)N(L*) <= 2 in d = 5 [B exact + C + L]; Lemma B (a local maximiser has N = N*) [C+L+B]; Lemma L (certified
neighbourhood where Lambda_5 strictly wins, tangent slice) [B+C]; Reduction R (a counterexample lies in a thin polytope
of the D5 or A5^3 cone) [C+L]; searches find nothing above 7/5 [X].

UPDATE 2026-12-16 (F16-D, VERIFIED accept_with_notes): new exact fact (Lemma E, rational arithmetic): Bavard's
Lambda_5 saturates the A5^3-cone cap of Theorem 1 with equality (N(P) = 2/5 exactly, N(Q) = 49/10 exactly,
raw product = 49/25 = (7/5)^2 exactly) [B exact + C + L]. A candidate universal per-cone cap N(Q) <= 49/10, which
would have given a clean decoupled proof of U5 = 7/5, is REFUTED by an exact-enough counterexample in the D5
cone (N(Q) = 4.920333, joint product 1.934621, still under 7/5) [X]. So only a genuinely joint (non-separable)
bound on N(P)*N(Q) can close the gap. Four independent search methods agree nothing above 49/25 exists in the
D5/A5^3 cones, but this stays [X]. U5 = sqrt2 unchanged; gap 7/5 <= M_5 <= sqrt2 still open.

### C7. The minimax lattice of Phi_3 is the max-min lattice
Statement. The lattice that realises Phi_3 (inf over L of the sup over scales of the relative loss) is mcc, the same
lattice as in C1. In other words, the minimax over all scales is decided by the large scales.
Status. Tier X: the frustopt minimiser is mcc, with Phi_3 ~ 6.845e-4. Certified so far: Phi_3 > 3e-4 (F8-A2, [B]).
Strategy: a certified upper bound is a single evaluation at mcc; the lower bound needs the C3 machinery applied to
the minimax functional.
UPDATE 2026-12-16 (F16-P, not conclusive): a sound shortcut (reuse the proved local box around mcc, F8-A2,
F_S >= 6.84e-4, complete, 0 failed) was added to the certifier and smoke-tested, then launched as a real global
run targeting t = 6.84e-4. Left running (checkpointed, single core): after 38 min it had closed 99.42% of the
root volume but had not yet reached boxes small enough for the shortcut to fire. No change to the certified
bound (still Phi_3 > 3e-4). To resume: experiments/F16_followup/P/RESULT.md section on reproduction; or switch
to the Rust-interval route the PREREG originally suggested, which may be faster.

### C8. Torquato-Stillinger picture in d = 3, at the lattice level
Statement. For the completely monotone f_16 at density one, mcc has a lower energy than FCC, BCC and every FCC/BCC
coexistence (Maxwell construction). Moreover, the literal form of the conjecture already fails among FCC and BCC
alone (re-entrance).
Status. F12-H3 Theorems 1-3 [C+B], verified accept_with_notes. The certified relative margins are tiny (about
1.5e-26).
Not shown: competitors that are not lattices (periodic configurations with several points per cell). Any wording
"counterexample to the Torquato-Stillinger conjecture" needs those competitors.
Correction (fact-check 2026-12-15): beating FCC, BCC and every coexistence with the mcc lattice alone already
contradicts the conjecture for this potential (F12/H3/VERIFY.md). We still do not call it a counterexample, because
the mcc lattice is not shown to be the ground state and configurations that are not lattices were not tested.

## Order of attack (proposed)
1. Collect the verifier verdicts of F12-H1 and F12-H4. If both accept, C1 and C3 (a >= 24) enter the paper.
2. C3 sharp: close (a_c + eps, 24) with the scale a as an interval variable in the Rust certifier.
3. C2, then C4: the full Pareto front, and the selection law along it.
4. C6: dimensions 4 and 5 (exploration with Rust, then certification where it is feasible).
5. C5': cone implies first order (a hand proof, supported by the certified Landau coefficients of F12-H2).
6. In parallel: literature check of C1 against Conway-Sloane 1994 and Berge-Martinet.

## Status update 2026-12-15 (F12 complete, all four verified)
C1 [B] verified; C3 for a >= 24 [C+B+B*] verified; C5 (no tricritical point) [B] verified; C8 [C+B] verified. Open: C2, C3 on (a_c, 24), C4, C5', C6, C7.
UPDATE 2026-12-16 (F15-N, VERIFIED accept_with_notes): non-lattice periodic configurations with k = 2..8 points per
cell at a = 16, 24, 40: nothing below mcc [X] (200 starts per k; weak for k >= 5; the refined end points are NOT
local minima, they descend to lattices). mcc dynamical matrix positive at all sampled wave vectors [B]. Still open.

