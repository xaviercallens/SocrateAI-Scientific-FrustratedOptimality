/-
  LeechZeros51.lean — Leech track, milestone M3' of `lean/ROADMAP_LEECH.md`, disk form (the
  "squares" form of F1-bis/F5 is not claimed here; the statement choice is Xav's).

  Summary of the files `LeechZeros51_A … _Z17.lean`: 51 of the 51 zeros of F1-bis/F5
  (`experiments/F1_leech_zeros/zeros_1000.json`, indices 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50) each have a certificate giving
  exactly one zero of `LSeries leechCoeff` in a closed disk, inside the open disk, with the series
  convergent there. The 51 disks are pairwise disjoint (checked on the imaginary parts), so the
  count 51 is a count of distinct zeros. Zero #17 (Re ≈ 12.0027, closest to the abscissa) uses the τ table up to n = 170 (`LeechTau170.lean`, `LeechZeroGen3.lean`).

  F6: the zero #45 gives a zero with 12.6961 < Re s < 12.6966, hence Re s > 12.6864 (LL-12).

  STATUS: producer's proofs, proposed tier A (awaiting review).
-/
import FrustratedOptimality.LeechZeros51_A
import FrustratedOptimality.LeechZeros51_B
import FrustratedOptimality.LeechZeros51_C
import FrustratedOptimality.LeechZeros51_D
import FrustratedOptimality.LeechZeros51_E
import FrustratedOptimality.LeechZeros51_F
import FrustratedOptimality.LeechZeros51_Z30
import FrustratedOptimality.LeechZeros51_G
import FrustratedOptimality.LeechZeros51_H
import FrustratedOptimality.LeechZeros51_I
import FrustratedOptimality.LeechZeros51_J
import FrustratedOptimality.LeechZeros51_Z41
import FrustratedOptimality.LeechZeros51_Z42
import FrustratedOptimality.LeechZeros51_Z43
import FrustratedOptimality.LeechZeros51_Z44
import FrustratedOptimality.LeechZeros51_M
import FrustratedOptimality.LeechZeros51_Z46
import FrustratedOptimality.LeechZeros51_Z47
import FrustratedOptimality.LeechZeros51_Z48
import FrustratedOptimality.LeechZeros51_Z49
import FrustratedOptimality.LeechZeros51_Z50
import FrustratedOptimality.LeechZeros51_Z17

open Complex Metric

namespace FrustratedOptimality.Zeros51

open FrustratedOptimality.Leech FrustratedOptimality.ZeroGen

/-- (A, B, D, Rd): centre (A + B i)/D and radius 1/Rd of the 51 certified disks, by height. -/
def boxes : List (ℤ × ℤ × ℕ × ℕ) :=
  [(12384014946450079047, 23329959574805830254, 1000000000000000000, 24727),
   (12350432862311342961, 38414908657392303605, 1000000000000000000, 17479),
   (12222456435371151561, 52450430441303569603, 1000000000000000000, 48674),
   (12047290812074455102, 57113415278788522496, 1000000000000000000, 3420561),
   (12015760138184953225, 71660158752667758398, 1000000000000000000, 81880456),
   (12422646265427692058, 85856483493532622595, 1000000000000000000, 14622),
   (12059175379332771375, 98760380817119719069, 1000000000000000000, 1385385),
   (12014652127630115876, 101711899206636127266, 1000000000000000000, 127342332),
   (12078664176487169127, 113507606684275929285, 1000000000000000000, 898569),
   (12387241284556653330, 132540076547860193439, 1000000000000000000, 21156),
   (12459000292605348008, 147952318726133327182, 1000000000000000000, 14800),
   (12038606600482755477, 160905642040340164768, 1000000000000000000, 7460900),
   (12021275730774842559, 177623634805440853523, 1000000000000000000, 56399457),
   (12371141732010005220, 194045531086427482520, 1000000000000000000, 25071),
   (12020815658513535023, 209670143203452146711, 1000000000000000000, 51888428),
   (12563373947720398360, 223359132308685587508, 1000000000000000000, 7700),
   (12422929038489719830, 256941574285803370280, 1000000000000000000, 17231),
   (12002652698686614397, 269768526300604256796, 1000000000000000000, 24324337546),
   (12151212815761944272, 285796129873427156574, 1000000000000000000, 236978),
   (12385664392711963822, 303587245730909552398, 1000000000000000000, 22226),
   (12267823711745684643, 318839359396798367187, 1000000000000000000, 51851),
   (12546518044229093613, 332976481363289389765, 1000000000000000000, 8157),
   (12376943132245932466, 348111307558460023783, 1000000000000000000, 22513),
   (12604187026038850988, 394557070671839777230, 1000000000000000000, 9087),
   (12287961188986724232, 428305669500051609610, 1000000000000000000, 35095),
   (12142572266856888108, 441307997846938315969, 1000000000000000000, 265909),
   (12074279063741643578, 456974815114549874574, 1000000000000000000, 1791888),
   (12068206764097193925, 474238559315154368474, 1000000000000000000, 1697349),
   (12689061908468365985, 503666431478150704772, 1000000000000000000, 5721),
   (12379420207420952151, 518696156836397219756, 1000000000000000000, 20612),
   (12015744052766719537, 532492943121234611694, 1000000000000000000, 118210689),
   (12631611581255658526, 565521060421640419118, 1000000000000000000, 5356),
   (12217069337005120410, 595060523862617586147, 1000000000000000000, 77550),
   (12368802233478970094, 612944174285065283874, 1000000000000000000, 24958),
   (12320115703012172457, 628564732347309163330, 1000000000000000000, 33350),
   (12441198681003894377, 674903124858457170663, 1000000000000000000, 22968),
   (12267973416752124055, 703689592262583577124, 1000000000000000000, 55596),
   (12149537937672599484, 720517608422480539643, 1000000000000000000, 216792),
   (12557526586802087309, 750345066114329169088, 1000000000000000000, 7839),
   (12304024922408391814, 765367987957501961322, 1000000000000000000, 38780),
   (12214306540015773430, 783608160999288327676, 1000000000000000000, 95362),
   (12112762425836804555, 799575621333756711497, 1000000000000000000, 596009),
   (12082076135110928793, 812503912821140314672, 1000000000000000000, 1298502),
   (12086639218382441960, 845421653816479595754, 1000000000000000000, 1162390),
   (12226155670768153820, 860334552338969896893, 1000000000000000000, 72515),
   (12696350753612003131, 875011242135889380882, 1000000000000000000, 6150),
   (12068849197751509479, 894038484571792950100, 1000000000000000000, 1498497),
   (12238015548258548030, 908466030104970119423, 1000000000000000000, 61905),
   (12081058048184906892, 921856328074788044686, 1000000000000000000, 1637183),
   (12276722049010936082, 955324845863136948106, 1000000000000000000, 45405),
   (12388193226550444886, 984375468361128777209, 1000000000000000000, 20347)]

noncomputable def centre (e : ℤ × ℤ × ℕ × ℕ) : ℂ := ((e.1 : ℂ) + (e.2.1 : ℂ) * I) / (e.2.2.1 : ℂ)

noncomputable def radius (e : ℤ × ℤ × ℕ × ℕ) : ℝ := 1 / (e.2.2.2 : ℝ)

theorem boxes_length : boxes.length = 51 := rfl

/-- Each disk contains exactly one zero; it lies in the open disk; the series converges there. -/
theorem boxes_zero : ∀ e ∈ boxes, ∃ z : ℂ, ‖z - centre e‖ < radius e ∧
    LSeries leechCoeff z = 0 ∧ LSeriesSummable leechCoeff z ∧
    ∀ y ∈ closedBall (centre e) (radius e), LSeries leechCoeff y = 0 → y = z := by
  intro e he
  simp only [boxes, List.mem_cons, List.not_mem_nil, or_false] at he
  rcases he with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  exacts [zero0,
    zero1,
    zero2,
    zero3,
    zero4,
    zero5,
    zero6,
    zero7,
    zero8,
    zero9,
    zero10,
    zero11,
    zero12,
    zero13,
    zero14,
    zero15,
    zero16,
    zero17,
    zero18,
    zero19,
    zero20,
    zero21,
    zero22,
    zero23,
    zero24,
    zero25,
    zero26,
    zero27,
    zero28,
    zero29,
    zero30,
    zero31,
    zero32,
    zero33,
    zero34,
    zero35,
    zero36,
    zero37,
    zero38,
    zero39,
    zero40,
    zero41,
    zero42,
    zero43,
    zero44,
    zero45,
    zero46,
    zero47,
    zero48,
    zero49,
    zero50]

/-- The disks are pairwise separated, on the imaginary parts (rational check). -/
theorem boxes_sepQ : boxes.Pairwise (fun e f =>
    1 / (e.2.2.2 : ℚ) + 1 / f.2.2.2 ≤ |(e.2.1 : ℚ) / e.2.2.1 - f.2.1 / f.2.2.1|) := by
  decide +kernel

/-- Every disk lies in Re s > 12 (rational check). -/
theorem boxes_reQ : boxes.all (fun e => decide (12 + 1 / (e.2.2.2 : ℚ) < (e.1 : ℚ) / e.2.2.1)) = true := by
  decide +kernel

theorem sep_of_q {e f : ℤ × ℤ × ℕ × ℕ}
    (h : 1 / (e.2.2.2 : ℚ) + 1 / f.2.2.2 ≤ |(e.2.1 : ℚ) / e.2.2.1 - f.2.1 / f.2.2.1|) :
    radius e + radius f ≤ dist (centre e) (centre f) := by
  have h1 := (Rat.cast_le (K := ℝ)).mpr h
  push_cast at h1
  have h2 : (centre e - centre f).im = (e.2.1 : ℝ) / e.2.2.1 - f.2.1 / f.2.2.1 := by
    rw [Complex.sub_im, centre, centre, im_of_parts, im_of_parts]
  rw [dist_eq_norm]
  refine h1.trans ?_
  rw [← h2]
  exact Complex.abs_im_le_norm _

theorem re_of_q {e : ℤ × ℤ × ℕ × ℕ} (h : 12 + 1 / (e.2.2.2 : ℚ) < (e.1 : ℚ) / e.2.2.1) {z : ℂ}
    (hz : ‖z - centre e‖ < radius e) : 12 < z.re := by
  have h1 := (Rat.cast_lt (K := ℝ)).mpr h
  push_cast at h1
  have h2 := (Complex.abs_re_le_norm (z - centre e)).trans hz.le
  rw [Complex.sub_re, centre, re_of_parts, abs_le] at h2
  unfold radius at h2
  linarith [h2.1]

/-- Disjoint disks, each with a zero: as many distinct zeros as disks. -/
theorem exists_finset_of_pairwise {P : ℂ → Prop} :
    ∀ l : List (ℤ × ℤ × ℕ × ℕ),
      l.Pairwise (fun e f => radius e + radius f ≤ dist (centre e) (centre f)) →
      (∀ e ∈ l, ∃ z : ℂ, ‖z - centre e‖ < radius e ∧ P z) →
      ∃ S : Finset ℂ, S.card = l.length ∧
        ∀ z ∈ S, P z ∧ ∃ f ∈ l, ‖z - centre f‖ < radius f := by
  intro l
  induction l with
  | nil => intro _ _; exact ⟨∅, rfl, fun z hz => by simp at hz⟩
  | cons e l ih =>
    intro hp hz
    rw [List.pairwise_cons] at hp
    obtain ⟨S, hS, hSP⟩ := ih hp.2 fun f hf => hz f (List.mem_cons_of_mem e hf)
    obtain ⟨z, hze, hPz⟩ := hz e List.mem_cons_self
    have hzS : z ∉ S := by
      intro hzS
      obtain ⟨-, f, hf, hzf⟩ := hSP z hzS
      have h1 := hp.1 f hf
      have h2 : dist (centre e) (centre f) < radius e + radius f := by
        calc dist (centre e) (centre f) ≤ dist (centre e) z + dist z (centre f) := dist_triangle _ _ _
          _ < radius e + radius f := by
            rw [dist_comm, dist_eq_norm, dist_eq_norm]
            exact add_lt_add hze hzf
      linarith
    refine ⟨insert z S, ?_, fun y hy => ?_⟩
    · rw [Finset.card_insert_of_notMem hzS, hS, List.length_cons]
    · rcases Finset.mem_insert.mp hy with rfl | hy
      · exact ⟨hPz, e, List.mem_cons_self, hze⟩
      · obtain ⟨h1, f, hf, h2⟩ := hSP y hy
        exact ⟨h1, f, List.mem_cons_of_mem e hf, h2⟩

/-- **M3' (disk form).** At least 51 distinct zeros of the Leech Dirichlet series in its
half-plane of absolute convergence Re s > 12, the series converging at each; each lies alone in
its disk `boxes` (radius ≤ 2·10⁻⁴). -/
theorem leech_LSeries_zeros_M3p : ∃ S : Finset ℂ, S.card = 51 ∧
    ∀ z ∈ S, LSeries leechCoeff z = 0 ∧ LSeriesSummable leechCoeff z ∧ 12 < z.re := by
  have hsep : boxes.Pairwise (fun e f => radius e + radius f ≤ dist (centre e) (centre f)) :=
    boxes_sepQ.imp fun h => sep_of_q h
  have hz : ∀ e ∈ boxes, ∃ z : ℂ, ‖z - centre e‖ < radius e ∧
      (LSeries leechCoeff z = 0 ∧ LSeriesSummable leechCoeff z ∧ 12 < z.re) := by
    intro e he
    obtain ⟨z, h1, h2, h3, -⟩ := boxes_zero e he
    have hre := of_decide_eq_true (List.all_eq_true.mp boxes_reQ e he)
    exact ⟨z, h1, h2, h3, re_of_q hre h1⟩
  obtain ⟨S, hS, hSP⟩ := exists_finset_of_pairwise boxes hsep hz
  exact ⟨S, hS.trans boxes_length, fun z hz => (hSP z hz).1⟩

/-- **F6 (lower bound for sup Re ρ).** The zero #45 lies in 12.6961 < Re s < 12.6966,
875.0110 < Im s < 875.0115. -/
theorem leech_LSeries_zero_F6 :
    ∃ s : ℂ, 12.6961 < s.re ∧ s.re < 12.6966 ∧ 875.0110 < s.im ∧ s.im < 875.0115 ∧
      LSeries leechCoeff s = 0 ∧ LSeriesSummable leechCoeff s := by
  obtain ⟨s, hs, h0, hsum, -⟩ := zero45
  have h1 := (Complex.abs_re_le_norm _).trans hs.le
  have h2 := (Complex.abs_im_le_norm _).trans hs.le
  rw [Complex.sub_re, re_of_parts, abs_le] at h1
  rw [Complex.sub_im, im_of_parts, abs_le] at h2
  refine ⟨s, ?_, ?_, ?_, ?_, h0, hsum⟩
  · norm_num at h1 ⊢; linarith [h1.1]
  · norm_num at h1 ⊢; linarith [h1.2]
  · norm_num at h2 ⊢; linarith [h2.1]
  · norm_num at h2 ⊢; linarith [h2.2]

/-- **F6, as an existence.** Some zero of the Leech series has Re s > 12.6864, so the supremum
of the real parts of its zeros is at least 12.6864. -/
theorem leech_LSeries_zero_re_gt_F6 :
    ∃ s : ℂ, 12.6864 < s.re ∧ LSeries leechCoeff s = 0 ∧ LSeriesSummable leechCoeff s := by
  obtain ⟨s, h1, -, -, -, h0, hsum⟩ := leech_LSeries_zero_F6
  exact ⟨s, by linarith, h0, hsum⟩

end FrustratedOptimality.Zeros51
