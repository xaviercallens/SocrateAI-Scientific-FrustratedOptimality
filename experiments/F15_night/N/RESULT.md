# F15-N. Non-lattice periodic competitors of mcc: result (2026-12-15, producer report, not verified)

Tiers: [A] Lean, [B] Arb certified, [B*] float64 outward-rounded, [C] hand proof, [L] cited, [X] floating point.
No novelty claim. Wording rule of the prereg: a negative search is [X] evidence, never a proof that mcc is the ground
state.

## 1. Statement

For f_a(r^2) = e^{-pi a r^2} + a^{-3/2} e^{-pi r^2/a} at density one, a = 16, 24, 40, and periodic configurations with
k = 2..8 points per cell:
- (N1) The dynamical matrix of the mcc lattice is positive definite at 4095 grid wave vectors (16^3 grid of the
  reciprocal cell) and at 240 wave vectors near Gamma (|q| = 1e-1..1e-4, 60 directions), for each a [B at these points].
- (N2) A multistart search (200 starts for each k, every start polished at a = 16, 24 and 40; 21 (k, a) pairs) found
  no configuration below mcc [X]. Ten classic non-Bravais structures and all decorated 2-point sets of index 3 and 4
  are also above mcc [X].
- (N3) The lowest non-lattice local minimum found has, at a = 16 (k = 4),
  E_X - E_mcc = 2.7614190303433771021e-26 +- 2.8e-46, i.e. (E_X - E_mcc)/m_mcc = 0.38741191314855526419 +- 4.8e-21 [B],
  for the exact configuration stored in refined/k4_a16.0.json. All 21 per-pair best gaps are certified
  positive [B] (table in section 4).
- Kill criterion (a periodic configuration below mcc, certified [B]): NOT fired.

## 2. Setting and normalisation

Energy per particle of a k-point configuration with period lattice Lambda (covolume k) and points p_i (pair sum, no
factor 1/2, as in F12-H3):
E = (1/k) sum_{i,j} sum_{l in Lambda}' f_a(|p_j - p_i + l|^2) = 1 - a^{-3/2} + m,
m = (1/k) sum' e^{-pi a |p_j - p_i + l|^2} + (1/k^2) sum_{xi in Lambda*, xi != 0} e^{-pi a |xi|^2} |S(xi)|^2,
S(xi) = sum_i e^{2 pi i xi.p_i} [C: Poisson on the wide Gaussian; f-hat = f]. For k = 1 this is m_L = (theta_L(a) - 1) +
(theta_{L*}(a) - 1) (F12-H3 Lemma 0 at v = 1). Gaps below are E_X - E_mcc = m_X - m_mcc and m_X/m_mcc - 1.
Reference values (Arb): m_mcc = 7.1279e-26 (a = 16), 4.7574e-39 (a = 24), 2.1193e-65 (a = 40).
Tropical descriptors: dmin2 = smallest squared distance; qmin2 = smallest |xi|^2 with S(xi) != 0. As a grows,
-(1/(pi a)) log m_X tends to tau(X) = min(dmin2, qmin2) (elementary, same argument as SH; not written out here) and
tau(mcc) = (1 + sqrt2)/2 = 1.20711.

## 3. What was done, with tiers

N1, phonons (phonon.py, it04, it09). D(q) = sum_{l != 0} Phi(l)(1 - cos 2 pi q.l), narrow part in real space, wide
part by Poisson; truncation bounded by an explicit tail added to every entry; positivity by the three leading minors
(Sylvester). Results: 4095/4095 grid points positive at each a (400 bits); near Gamma 240/240 positive at each a
(400 bits for a = 16, 24; 1100 bits for a = 40). The acoustic ratio m3/m2 / (|q|^2 e^{-pi a N_mcc}) tends to 1.04e5,
2.54e5, 7.47e5 (a = 16, 24, 40). Control: Poisson form = direct real-space float sum at a = 2 to 1.4e-14 (it04).
Tier: [B] at the sampled q only. Reduction [C, sketch]: for a Bravais lattice with inversion symmetry the
strain/displacement cross terms vanish for q not in Lambda*, so local stability against all periodic perturbations is
"lattice Hessian positive" plus "D(q) > 0 for q != 0"; the lattice part is the F11/F12 lattice result (not redone).

N2, search (nlib.py, search.py, search2.py, it07, it08, analyze.py, it10). Key technical point [X, LOG rows 1b-2]:
near any good configuration S(xi) must cancel to about e^{-pi a N/2} at short xi, so float64 has a floor
|S|^2 ~ 1e-32 that is far above m_mcc at a = 24 and 40. The search therefore runs a float64 structure finder at
a = 16 (stage A), then snaps fractional coordinates to rationals P/q and polishes at each target a with S computed
from exact roots of unity plus small float offsets (stage B). Check (it03): 95 mcc supercells give m/m_mcc - 1 within
2.7e-14 at all three a. Start design per 10 starts: 5 random (stage A at 16), 3 continuation in a from a0 = 2, 5, 8,
2 random decorated sublattices (exact rational points, cell optimised).
Important for the reading of the metric: at a = 24 and 40 the 200 local searches of a given k start from the same 200
stage-A results as at a = 16 (continuation in a), not from 200 new random configurations.

Search table (it06_search_table.md; "mcc" = lattice with |gap| < 1e-8; lattices = closed under differences to 1e-4;
"best non-lattice" = before refinement, includes unconverged approaches to mcc, see the refined table instead):

| k | starts per a | reached mcc (a = 16 / 24 / 40) | other lattices | non-lattice ends |
|---|---|---|---|---|
| 2 | 200 | 111 / 106 / 103 | 59-66 | 30-33 |
| 3 | 200 | 98 / 98 / 96 | 62-64 | 39-40 |
| 4 | 200 | 81 / 81 / 79 | 57-60 | 59-62 |
| 5 | 200 | 9 / 3 / 3 | 59-60 | 131-138 |
| 6 | 200 | 1 / 1 / 1 | 59 | 140 |
| 7 | 200 | 0 / 0 / 1 | 55-56 | 144 |
| 8 | 200 | 2 / 6 / 6 | 52-56 | 142 |

The rate at which the known optimum mcc is reached measures the power of the search: good for k <= 4, poor for
k >= 5 (the random starts at k >= 5 mostly stall in high local minima, gaps up to 1e29 at a = 40 for k = 7).

Classic structures (it07): hcp, dhcp, wurtzite, beta-tin, A15, diamond and a square-layer stacking stay far above
mcc where they stay non-lattice (smallest gap_rel: dhcp 17.1 at a = 16, hcp 596 at a = 24); three structures relax
into mcc. Systematic decorated sets (it08): k = 2 all 131 sets of index 3 and 4 (49 are lattices); best non-lattice
gap 2.795 (a = 16) and 42.6 (a = 40), a balanced set with dmin2 = qmin2 = 1.1733 at a = 40. k = 3: all 1201 sets of
index 4, 5, 6 (91 lattices); best non-lattice gap 6.393 (a = 16) and 898.6 (a = 40) (it08_output.txt). In it08 the
points are fixed at their rational positions and only the cell is optimised, from 2 random initial cells per set.

## 4. N3: certified gaps of the refined best non-lattice configuration of each pair [B]

cert_config.py: Arb (512 bits), exact configuration read from the JSON file (floats are dyadic rationals; the cell is
rescaled to density one in Arb), complete enumeration below R2 = 1.25 + 60/(pi a), tails bounded by packing counts
with the certified minimal distances. Control: reproduces the F12-H3 FCC gap at a = 16 (1.4391083936549192946e-26)
and gives a ball around 0 for mcc and an mcc supercell. Full table: it11_table.md. Extract:

| k | a | gap_rel [B] | gap E_X - E_mcc [B] | dmin2 | qmin2 |
|---|---|---|---|---|---|
| 4 | 16 | 0.38741191314855526419 +- 4.8e-21 | 2.7614190303433771021e-26 +- 2.8e-46 | 1.21132 | 1.12365 |
| 2 | 16 | 0.49525862935256720029 +- 3.4e-21 | 3.5301356453422636123e-26 +- 7.3e-48 | 1.20472 | 1.12840 |
| 2 | 24 | 1.7201929301702965793 +- 4.0e-20 | 8.1836379091448870612e-39 +- 4.1e-59 | 1.19105 | 1.13827 |
| 4 | 24 | 3.6705445238484836264 +- 2.2e-20 | 1.7462231582126582326e-38 +- 4.2e-58 | 1.17789 | 1.15033 |
| 2 | 40 | 13.941169258816722173 +- 4.4e-19 | 2.9546172571934254940e-64 +- 2.5e-84 | 1.17970 | 1.14784 |
| 4 | 40 | 29.610281342568067590 +- 3.6e-19 | 6.2754455254730706884e-64 +- 2.3e-84 | 1.17346 | 1.15625 |

The two lowest (k = 2 and k = 4 at a = 16) are 12-coordinated layered structures with one free internal coordinate:
their nearest distances (dmin2 1.2047 and 1.2113) are as large as mcc's or larger, but a structure-factor peak at
qmin2 ~ 1.12-1.13 costs them; that cost grows like e^{pi a (1.2071 - qmin2)} with a, as seen in the table.
Largest tropical value tau = min(dmin2, qmin2) seen among non-lattice configurations: 1.1733 (k = 2 decorated set,
it08), against 1.2071 for mcc [X].

## 5. Metric (prereg)

- Number of (k, a) pairs searched with at least 200 starts: 21 of 21 (k = 2..8 x a = 16, 24, 40), with the caveat of
  section 3 (the a = 24, 40 searches continue the a = 16 stage A).
- Certified lowest gap E(best non-mcc) - E(mcc) among non-lattice local minima found: 2.7614190303433771021e-26
  (relative 0.3874) at a = 16, k = 4 [B]; at a = 24: 8.18e-39 (relative 1.720, k = 2); at a = 40: 2.95e-64
  (relative 13.94, k = 2) [B]. Lattice competitors are not counted here: among lattices mcc is the unique minimum for
  a >= 10.79296875 (F13-T1 / F12-H4, verified with notes; not redone).
- Kill: not fired.

## 6. What is NOT shown

- That mcc is the ground state among periodic configurations, even for k <= 8. The search is [X], local, and finite.
- The search is weak for k >= 5: mcc itself is reached by at most 9 of 200 starts there. Lower non-lattice
  structures at k = 5..8 may exist and were not found.
- Starts at a = 24, 40 are continuations of the a = 16 structure finder, not independent random starts.
- The certified gaps are values at single exact configurations. They do not certify that these are local minima, nor
  that they are the lowest non-lattice configurations.
- N1 is certified only at sampled wave vectors; the continuum of q (in particular the acoustic region q -> 0) and the
  combined strain-phonon Hessian are not certified. Local stability of mcc against all periodic perturbations is
  therefore [X] with [B] samples.
- Non-periodic configurations, and periodic ones with k > 8, are not tested. Densities other than one are not tested.
- The tropical limit tau(X) for periodic configurations is stated, not proved here.
- Not verified by a second party.

## 7. Reproduction (from this directory; prefix every command with taskset -c 2,3 nice -n 10, ulimit -v 4000000)

PY=/mnt/data/xdev-cache/venv-jax-uv/bin/python (numpy, scipy); ARB=/mnt/data/xdev-cache/venv-arb/bin/python (python-flint)
- $PY it01_validate.py ; $PY it03_precise_check.py ; $ARB it04_phonon_crosscheck.py
- $ARB phonon.py 16 16 ; $ARB phonon.py 24 16 ; $ARB phonon.py 40 16          (it04_phonon_output.txt)
- $ARB it09_phonon_gamma.py 16 24 ; PHONON_PREC=1100 $ARB it09_phonon_gamma.py 40   (it09_output.txt)
- bash run_search.sh "2 3 4 5 6 7 8"   (200 starts per k, seed 2026, scratch/runs3/; resumable)
- $PY analyze.py scratch/runs3 > it06_search_table.md
- $PY it07_named.py ; $PY it07b_wurtzite_followup.py ; $PY it08_decorated.py 2 scratch/dec/k2.jsonl (and 3) ; $PY it08_summary.py
- $PY it10_refine.py 2 3 4 5 6 7 8 ; bash it11_cert.sh k2 k3 k4 k5 k6 k7 k8   (it11_cert_output.jsonl, it11_table.md)
- Single certificate: $ARB cert_config.py 16 scratch/refined/k4_a16.0.json
Large files (scratch/) are git-ignored. The 21 refined configurations certified in N3 are copied to refined/ (small
JSON files), so N3 can be re-run from git alone: $ARB cert_config.py 16 refined/k4_a16.0.json.
