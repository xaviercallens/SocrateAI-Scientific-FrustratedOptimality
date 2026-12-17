# F18 pilot: re-run of the reviewer's and the verifier's scripts

**Pilot, not part of the preregistered test.** These runs were done before `../PREREG.md` was frozen. They only
reproduce the numbers quoted in the beyond-lattices review and in its verification. No tier. Not certified.

Date: 2026-12-17. Repo HEAD at the time: `6570d49`. Producer: Claude (track prereg-beyond, round 1).

## Provenance

The scripts are byte-for-byte copies (same SHA-256) of:

| copy | original |
|---|---|
| `review/oned_basis.py` | `/mnt/data/xdev-cache/tmp/claude-1000/s/961844687342/scratchpad/lit/scripts/oned_basis.py` |
| `review/checks.py` | `.../scratchpad/lit/scripts/checks.py` |
| `review/twod.py` | `.../scratchpad/lit/scripts/twod.py` |
| `review/twod_classify.py` | `.../scratchpad/lit/scripts/twod_classify.py` |
| `verifier/oned.py` | `.../scratchpad/vb/code/oned.py` |
| `verifier/q5q6.py` | `.../scratchpad/vb/code/q5q6.py` |
| `verifier/twod_check.py` | `.../scratchpad/vb/code/twod_check.py` |
| `verifier/units.py` | `.../scratchpad/vb/code/units.py` |

`review/` = scripts of the review author. `verifier/` = scripts of the independent verifier. The verifier's
`zb.py` and `oa.py` (literature searches over the network) were not copied: they are not computations.

SHA-256 of the scripts:

```
3e3236072e7d9bccb7a75f4b3c1eceda061a415b8eb4caace3a8329acb45f42f  review/oned_basis.py
eb9ae19278a70f4d41ecb55e015f1c5d3ff502f89303707947c250c5cdf8b0f1  review/checks.py
c85a56b1c2991dfe6326c872bb2868a35812d9de325d520f87544b04f21efc68  review/twod.py
106f167e15c5a8d5f081eb7026334ebf9ab44ba8d40bea748b219c289fc2e545  review/twod_classify.py
00dbc68580810fd167583ae4d9438d0d09b5ae14003f256f34461cec83f7b0fe  verifier/oned.py
ee5dc9b1033e6a490d63418fb2b8ef8d2b4ac7c8e51623d975e9fac6c47aec2a  verifier/q5q6.py
24b02abe18be92f97bc45c2fbe7557ce792b06ee828e25d683e26c9a89b24d45  verifier/twod_check.py
5ff3866675f583cfd7bb232462807b7943c56de9d8732f9c0d99c0d9f1b17f6a  verifier/units.py
```

## Commands (run from this directory)

numpy scripts: `/usr/bin/python3` 3.14.4, numpy 2.3.5. flint script: `/mnt/data/xdev-cache/venv-arb/bin/python3`
3.14.7, python-flint 0.9.0. All runs are short (< 5 s CPU each), so `flock` was not needed.

```bash
for s in review/oned_basis review/checks review/twod review/twod_classify \
         verifier/q5q6 verifier/twod_check verifier/units; do
  /usr/bin/time -f "elapsed %e s, cpu %U s" taskset -c 2,3 nice -n 19 \
    /usr/bin/python3 -I $s.py > $s.out.txt 2> $s.time.txt
done
/usr/bin/time -f "elapsed %e s, cpu %U s" taskset -c 2,3 nice -n 19 \
  /mnt/data/xdev-cache/venv-arb/bin/python3 -I verifier/oned.py > verifier/oned.out.txt 2> verifier/oned.time.txt
```

All eight exited with rc = 0. Outputs: `*.out.txt`. Timings: `*.time.txt`.

## What the outputs show (compared with the review and the verification)

| quantity | review / verifier says | re-run gives | match |
|---|---|---|---|
| 1D two-point qℤ∪(qℤ+r), unit-level rank 1, q ≤ 30 (`oned_basis`) | only q ∈ {2,3,4,6} | `[(2, 1), (3, 1), (4, 1), (6, 1)]` | yes |
| 1D, primitive-ψ Möbius test, q ≤ 30, all r (`oned.py`) | hits only q = 2,3,4,6, ψ = 1 | same; D = 2; 1+3^{-s}; 1−2^{-s}+2·4^{-s}; 1−2^{-s}−3^{-s}+3·6^{-s} | yes |
| q = 5 formula of the review, ½(1+5^{-s})ζ+½L | refuted | mismatch at n = 5 (2 vs 1) | yes |
| corrected q = 5: ½(1+3·5^{-s})ζ+½L(s,(·/5)) | holds, n ≤ 600 | `True` | yes |
| q = 6 Bohr closure of Re(zeros of D) | ≈ [0.54, 0.71]; [0.5422, 0.7055] | grid [0.542, 0.705]; closed form [0.54222, 0.70553] | yes |
| q = 4 zeros of D on Re s = 1/2 | yes | σ = 0.5 (float) | yes |
| honeycomb = ((1+3^{-s})/2) ζ_{A2} | norms ≤ 400 | `True` (both scripts) | yes |
| kagome = ((2+4^{-s})/3) ζ_{A2} | norms ≤ 400 | `True` (both scripts) | yes |
| Lieb = ((2+4^{-s})/3) ζ_{ℤ²} | norms ≤ 400 | `True` (both scripts); quotient {1: 2/3, 4: 1/3} | yes |
| units level, NO∪(NO+1), N = 2..8 | ℤ[ω]: one orbit for N = 2,3; ℤ[i]: N = 2 only | rank / orbits: ℤ[ω] 1,1,2,4,3,6,8; ℤ[i] 1,2,2,4,4,12,8 | yes |

## Limits of the pilot (read before using any number)

- Floating point in `oned_basis.py` (numpy rank), `twod_classify.py` (numpy rank), `checks.py` and `q5q6.py`
  (Bohr closures), and `oned.py` (complex character values, tolerance 1e-9). Exact (Fractions) in `twod.py`,
  `twod_check.py`, the q = 5 identity of `q5q6.py`, and the coefficient tables.
- `oned_basis.py` and `twod_classify.py` look at the unit level only. They do not test the higher gcd levels.
- `oned.py` checks finite support of a∗(μψ) only up to n = 1200; this is not a proof of the factorisation.
- The 2D factorisations are coefficient checks up to norm 300–400, not proofs.
- `checks.py` also prints diamond shell counts (3D). That part is outside the F18 scope and is not used.
- The re-run reproduces the pilot. It does not verify the mathematics. The preregistered experiments in
  `../PREREG.md` replace all of this with exact, finite tests.
