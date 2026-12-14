# F9 frontier: preregistration frame (2026-12-14, written before any F9 code)

Goal: results with more novelty and impact than F8, found by a Karpathy-style autoresearch loop
(one metric per hypothesis, one change per iteration, keep/discard, everything logged) under a fixed budget.

Process (workflow f9-frontier):
1. Literature and analogy review (three independent sweeps): number theory of zeros right of absolute convergence;
   universal optimality / energy minimisation; analogies in other fields (coding theory and Duursma zeta functions,
   modular bootstrap, geometric frustration in physics, robust/minimax optimisation).
2. Hypothesis elaboration: a ranked list written to HYPOTHESES.md BEFORE any test, each with: statement, why it would
   matter, ONE metric, a quick test, a kill criterion, known prior art. Seeds (may be dropped or replaced with reasons):
   S1 genus generalisation of T1 beyond unimodular lattices (Siegel-Weil / Eisenstein space);
   S2 certified 'frustration spectrum' sigma*(L) of the 24 Niemeier lattices and its dependence on the Coxeter number;
   S3 a bridge theorem linking the scale frustration Phi and the arithmetic frustration phi;
   S4 analogue for self-dual codes (Duursma zeta function, extremal codes);
   S5 asymptotics of sigma*(L) - d/2 in the rank; comparison with random lattices.
3. Quick tests of the top four, budget per hypothesis: at most 12 iterations and about 45 min CPU on cores 2,3.
4. Adversarial verification of every kept claim. 5. Synthesis and completeness critique.

Rules fixed now: tiers C/L/B/X as in the paper; certified numerics only with Arb; floats are Tier X; a falsified or
killed hypothesis is reported as such; no claim of novelty without the literature sweep saying where it was looked for;
nothing is added to the paper before verification; thresholds are not loosened after a result.
