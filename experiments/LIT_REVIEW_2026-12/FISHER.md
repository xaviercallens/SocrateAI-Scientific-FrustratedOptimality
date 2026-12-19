# Literature check: Dirichlet-series zeros as Fisher zeros (2026-12-19)

Producer note: this is a search report, proposed, no tier assigned, no novelty claim. Needs independent verification. Status: V = read in text, S = abstract/snippet only, U = unverified (recalled, not retrieved this session). **No source was read in full text in this session; no entry is V.**

| # | Citation | What it (appears to) show | Status |
|---|----------|--------------------------|--------|
| 1 | B. Julia, "Statistical theory of numbers", in Number Theory and Physics (Springer, 1990) | Free "Riemann gas": primes as particles with energies log p; Z = zeta(beta); divergence at s=1 is a Hagedorn point. Via web summary (Watkins page). Zeros not treated as Fisher zeros in the summary. | S |
| 2 | D. Spector, "Supersymmetry and the Moebius inversion function", CMP 127 (1990) | Fermionic variant Z_F = zeta(beta)/zeta(2beta) (secondary source). Nothing found on zeros. | S |
| 3 | J.-B. Bost, A. Connes, Hecke algebras, type III factors and phase transitions with spontaneous symmetry breaking in number theory (Selecta 1995) | System with H e_k = log k e_k, Z = zeta(beta), KMS phase transition at beta=1. Real-beta only; complex zeros are not the object. | U (recalled; secondary source only) |
| 4 | Connes-Marcolli, Lectures on Arithmetic NCG (arXiv math/0409520) | Zeta zeros as absorption spectrum of scaling action, not as Fisher zeros. Secondary source notes that Z=zeta does not by itself make zeros physically fundamental. | S |
| 5 | arXiv 2406.18981, "Exact Fisher zeros and thermofield dynamics across a quantum critical point" | Search snippet: two-level case gives equally spaced Fisher zeros, spacing 2pi/(E1-E2) (in time/complex-beta direction). Supports the two-level statement. | S |
| 6 | arXiv 2610.20016, metric-changing quasi-Hermitian quenches | Two-level sum of exponentials D(z) has zeros on a lattice/lines. Same toy. | S |
| 7 | arXiv 2312.01806, "Partition function zeros of zeta-urns" | Zeros of a grand-canonical model with zeta weights; related, not the Dirichlet-in-s reading. | S |
| 8 | arXiv 2307.06002, off-critical zeros of lattice energies near zeta | Epstein/Riesz lattice energies, zeros of lattice sums in s; no Fisher-zero framing seen. | S |
| 9 | arXiv 2411.18492 (Epstein zeta, binary forms, positive proportion on critical line) | Zeros of Epstein zeta (uncharged, Euler-product-free cases). No charges, no Fisher reading. | S |
| 10 | Jessen-Tornehave, Acta Math 77 (1945), mean motion of almost periodic functions | Recalled: mean number of zeros per height exists for Dirichlet polynomials/almost periodic functions, computed from the Bohr-torus integral (Jensen formula). Not retrieved this session. | U |
| 11 | Classical: Langer / Polya exponential-sum zeros (strips, asymptotic lines) | Recalled: zeros of finite exponential sums lie in a vertical strip, clustering near lines given by the Newton polygon. Search returned nothing. | U |
| 12 | Yang-Lee 1952; Fisher 1965 (Lectures in Theor. Phys. 7c) | Origin of zero-of-Z reading, complex temperature. Not retrieved. | U |

Not found: any source treating a signed (charge-weighted) lattice Dirichlet series sum a(n) n^-s as a Fisher-zero problem; no hit on Epstein sums with charges as partition functions.

## Conclusion on FrustratedMatter docs/FISHER_ZEROS.md

Supported (as analogy / by snippets, S only):
- Two-level model: zeros on a vertical line in beta with spacing 2pi/(E2-E1) (items 5, 6; elementary and already Lean-proved). Re beta = log|g2/g1|/(E2-E1) is elementary algebra.
- Z=zeta(beta) as a partition function with E=log n (items 1, 3): well established for real beta.

Must be softened:
- "Its zeros would then be Fisher zeros": mathematically only a renaming (Fisher zeros = zeros of Z in complex beta). No retrieved source shows physical content for Dirichlet zeros; item 4 warns against it. Say "can be read as", analogy only.
- "Julia/Bost-Connes are the nearest known objects": those have a(n)>0 and real-beta focus; they do not address complex zeros. State this.
- "No Fisher zero for beta > beta_dom ... phase-coexistence reading": own result F32 plus interpretation, unsupported by literature; keep as hypothesis.
- "sigma_B = last Fisher-zero temperature / quenched-phase picture": no source found; hypothesis.
- The Jessen-Tornehave density (point 3) is recalled (U): cite only after reading the original or a textbook (Levin, Distribution of zeros of entire functions; Besicovitch).
- Items 10-12 need reading before any citation.

Not checked: full texts, Google Scholar/MathSciNet coverage, Spector zeros, Lee-Yang for signed degeneracies, Rodgers/Sarnak-style zero statistics for Dirichlet polynomials.
