/- Level 2: axioms used by the main Leech theorems. Run through repro/lean.sh, which checks the output. -/
import FrustratedOptimality.LeechZeros
import FrustratedOptimality.LeechM2b

open FrustratedOptimality

#print axioms Leech.leechCoeff_LSeriesSummable
#print axioms Leech.leech_LSeries_ne_zero_of_fourteen_le_re
#print axioms Leech.leechCoeff_eq_sigma_sub_tau
#print axioms Leech.leech_LSeries_eq_zeta_sub_tau
#print axioms Leech.norm_tau_le
#print axioms Leech.leech_LSeries_ne_zero_of_twentyseven_halves_le_re
#print axioms M2d.leech_LSeries_ne_zero_of_3353_div_250_le_re
#print axioms Zero1.leech_LSeries_has_zero_beyond_abscissa
#print axioms M4.leech_LSeries_zeros_near_M3_unbounded
#print axioms M4.leech_LSeries_zeros_infinite
#print axioms Leech.a_small
#print axioms Leech.leech_zeta_has_zero_beyond_abscissa
#print axioms Leech.leech_zeta_infinitely_many_zeros_beyond_abscissa
