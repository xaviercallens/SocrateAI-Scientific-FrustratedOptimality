-- Adversarial mutant M5 (VR-21 / agy): replace prime 3 by 4 in `no_real_time`.
-- Expected outcome: Lean kernel MUST reject (t = pi / log 2 satisfies 2^(-it) = -1 and 4^(-it) = 1).
import Harmonic.BohrPoint
open Complex Harmonic.BohrPoint

theorem mutant_two_four : ¬ ∃ t : ℝ, (2 : ℂ) ^ (-(I * t)) = -1 ∧ (4 : ℂ) ^ (-(I * t)) = 1 :=
  no_real_time
