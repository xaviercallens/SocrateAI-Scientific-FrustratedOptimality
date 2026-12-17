/-
  LeechTau170.lean — Leech track, milestone M3': τ(n) for 101 ≤ n ≤ 170, checked against
  `tau_formula` by `decide +kernel` (first half here, second half in `LeechZeroGen3.lean`; split
  only to keep each file's kernel time short). Needed by the zero closest to the abscissa
  (Re ≈ 12.0027), whose certificate cuts the τ series after n = 170.

  No `native_decide`. STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechZeroGen2

open ArithmeticFunction
open scoped ArithmeticFunction.sigma

namespace FrustratedOptimality.ZeroGen

open FrustratedOptimality.Leech

/-- τ(101), …, τ(170). -/
def tauListExt : List ℤ :=
  [81742959102, 41767088832, -225755128648, -48807306240, -20380127040, 38305336752, 90241258356,
   107866805760, 73482676310, -61972223040, -45917755128, -16528605184, -85146862638,
   -64480268160, 90047003760, -189014559360, 65655879534, 124540889760, 115632958896,
   102825676800, 498319933, -166955487888, 77646351384, 77785143296, -359001100500, -45668121408,
   -262717201024, 338071388160, -4315678416, 66971388960, 631528759932, -198311113728,
   -178514816480, 371563845216, -353937956400, -583413304320, -297198746214, -112754509056,
   596793577940, 119045821440, 677211820992, -234995646528, -308865667656, -112181096448,
   620204022900, -35130991728, -427635232164, 268217998208, -1115433620850, 154219312800,
   -824447297848, 900676761600, 784811057562, 214837039872, -255232501440, 214308444672,
   1315116754406, -914804296320, -402206035896, -950091448320, -312162946368, -39964520664,
   -357832759588, -453553290624, 650708341920, 704042392032, 2754833892216, -356462346240,
   -1458379197393, 800535869280]

def tauZ3 (n : ℕ) : ℤ := (tauList100 ++ tauListExt).getD (n - 1) 0

def tauCheck3 (n : ℕ) : Bool :=
  decide (762048 * tauZ3 n
    = 65520 * (sigma 11 n : ℤ) + 696528 * (sigma 5 n : ℤ)
      - 691 * 254016 * (conv5 n : ℤ))

theorem tauCheck3_a : (List.range' 101 40).all tauCheck3 = true := by decide +kernel

end FrustratedOptimality.ZeroGen
