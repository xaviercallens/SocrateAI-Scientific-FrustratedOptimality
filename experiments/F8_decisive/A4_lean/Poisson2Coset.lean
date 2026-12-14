import Triangular.Poisson2Lat
import Triangular.PeriodicAsymptotic

/-!
# A4 Round 3, gap (c): coset sums over `PairIdx L v` and the algebra of eq. (14)

Pure bookkeeping, no analysis beyond a hypothesis `ShiftedPoisson` (shifted Poisson summation for the pair `(f, f̂)` on `L`, in the
coordinates of a `ℤ`-basis `b`, dual points `ξ_p = dualVec e₀ e₁ p₁ p₂`). Everything else is proved:

* `sum_pair_exp`: `Σ_{i,j} e^{2πi⟨ξ, v_i - v_j⟩} = |S(ξ)|²` with `S(ξ) = Σ_i e^{2πi⟨ξ,v_i⟩}`;
* `tsum_pairIdx_add`: `Σ'_{PairIdx} f(disp) + n f(0) = Σ_{i,j} Σ'_{l ∈ L} f(v_i - v_j + l)` (uses `hv`);
* `deficit_of_poisson`: from `ShiftedPoisson`, `covol L = n`, `EA α = f̂(0) - f(0)` (paper eq. (10)) the identity
  `DeficitIdentity L v α f T` with `T = (1/n²) Σ_{p ≠ 0} f̂(ξ_p) |S(ξ_p)|²`.
-/

namespace TriangularPeriodic.Poisson2

open scoped RealInnerProductSpace
open Real
open MeasureTheory

section algebra

variable {n : ℕ} (v : Fin n → Plane)

theorem sum_pair_exp (ξ : Plane) :
    ∑ i, ∑ j, Complex.exp (2 * π * Complex.I * ((inner ℝ ξ (v i - v j) : ℝ) : ℂ)) =
      ((Complex.normSq (∑ i, Complex.exp (2 * π * Complex.I * ((inner ℝ ξ (v i) : ℝ) : ℂ))) : ℝ) : ℂ) := by
  rw [← Complex.mul_conj]
  rw [map_sum, Finset.sum_mul]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [← Complex.exp_conj, ← Complex.exp_add]
  congr 1
  simp only [inner_sub_right, Complex.ofReal_sub, map_mul, Complex.conj_ofReal, Complex.conj_I,
    map_ofNat]
  ring

end algebra

section coset

variable {n : ℕ} (L : Submodule ℤ Plane) [DiscreteTopology L] [IsZLattice ℝ L] (v : Fin n → Plane)

theorem summable_all (f : Plane → ℝ) (hcos : ∀ c, Summable fun l : L => f (c + (l : Plane))) :
    Summable fun q : (Fin n × Fin n) × L => f ((v q.1.1 - v q.1.2) + (q.2 : Plane)) := by
  have h : Summable fun q : (Fin n × Fin n) × L => ‖f ((v q.1.1 - v q.1.2) + (q.2 : Plane))‖ := by
    rw [summable_prod_of_nonneg (fun _ => norm_nonneg _)]
    exact ⟨fun x => by simpa [Real.norm_eq_abs] using (hcos _).abs, Summable.of_finite⟩
  exact h.of_norm

theorem tsum_pairIdx_add (hv : ∀ i j, v i - v j ∈ L → i = j) (f : Plane → ℝ)
    (hcos : ∀ c, Summable fun l : L => f (c + (l : Plane))) :
    Summable (fun p : PairIdx L v => f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane))) ∧
    ∑' p : PairIdx L v, f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) + n * f 0 =
      ∑ i, ∑ j, ∑' l : L, f ((v i - v j) + (l : Plane)) := by
  classical
  obtain ⟨F, hFdef⟩ : ∃ F : (Fin n × Fin n) × L → ℝ,
      F = fun q => f ((v q.1.1 - v q.1.2) + (q.2 : Plane)) := ⟨_, rfl⟩
  have hFq : ∀ q, F q = f ((v q.1.1 - v q.1.2) + (q.2 : Plane)) := fun q => by rw [hFdef]
  have hFs : Summable F := by rw [hFdef]; exact summable_all L v f hcos
  obtain ⟨s, hs⟩ : ∃ s : Set ((Fin n × Fin n) × L),
      s = {q | (v q.1.1 - v q.1.2) + (q.2 : Plane) ≠ 0} := ⟨_, rfl⟩
  have hmem : ∀ q, q ∈ s ↔ (v q.1.1 - v q.1.2) + (q.2 : Plane) ≠ 0 := fun q => by rw [hs]; rfl
  have h1 : Summable (s.indicator F) := hFs.indicator s
  have h2 : Summable (sᶜ.indicator F) := hFs.indicator sᶜ
  let e : {q // q ∈ s} ≃ PairIdx L v := Equiv.subtypeEquivRight hmem
  have hsub0 : Summable (fun p : PairIdx L v => F p.1) := e.summable_iff.1 (hFs.subtype s)
  have hsub : Summable (fun p : PairIdx L v => f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane))) :=
    hsub0.congr fun p => hFq p.1
  have hsubt : ∑' p : PairIdx L v, f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) =
      ∑' q, s.indicator F q := by
    calc ∑' p : PairIdx L v, f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane))
        = ∑' p : PairIdx L v, F p.1 := tsum_congr fun p => (hFq p.1).symm
      _ = ∑' x : {q // q ∈ s}, F x := (e.tsum_eq (fun p : PairIdx L v => F p.1)).symm
      _ = _ := tsum_subtype s F
  have hcompl : ∑' q, sᶜ.indicator F q = n * f 0 := by
    rw [tsum_eq_sum (s := Finset.univ.image (fun i : Fin n => ((i, i), (0 : L))))]
    · rw [Finset.sum_image (fun a _ b _ h => by simpa using congrArg (fun q => q.1.1) h)]
      have : ∀ i : Fin n, sᶜ.indicator F ((i, i), (0 : L)) = f 0 := by
        intro i
        rw [Set.indicator_of_mem, hFq]
        · simp
        · rw [Set.mem_compl_iff, hmem]; simp
      simp [this]
    · intro q hq
      by_cases hqs : q ∈ s
      · exact Set.indicator_of_notMem (by simpa using hqs) _
      · exfalso
        apply hq
        have hz : (v q.1.1 - v q.1.2) + (q.2 : Plane) = 0 := by
          rw [hmem] at hqs; exact not_not.1 hqs
        have hij : q.1.1 = q.1.2 := by
          apply hv
          rw [eq_neg_of_add_eq_zero_left hz]; exact L.neg_mem q.2.2
        have hl : (q.2 : Plane) = 0 := by
          have := hz; rw [hij, sub_self, zero_add] at this; exact this
        refine Finset.mem_image.2 ⟨q.1.1, Finset.mem_univ _, ?_⟩
        have hl' : q.2 = 0 := Subtype.ext hl
        ext <;> simp [hij, hl']
  have hsplit : ∑' q, F q = ∑' q, s.indicator F q + ∑' q, sᶜ.indicator F q := by
    rw [← h1.tsum_add h2]
    exact tsum_congr fun q => (congrFun (Set.indicator_self_add_compl s F) q).symm
  have hprod : ∑' q, F q = ∑ i, ∑ j, ∑' l : L, f ((v i - v j) + (l : Plane)) := by
    have := hFs.tsum_prod' (fun x => by rw [hFdef]; exact hcos (v x.1 - v x.2))
    rw [this, tsum_fintype, Fintype.sum_prod_type]
    refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
    exact tsum_congr fun l => hFq _
  refine ⟨hsub, ?_⟩
  rw [hsubt, ← hprod, hsplit, hcompl]

end coset

section core

variable {n : ℕ} (L : Submodule ℤ Plane) [DiscreteTopology L] [IsZLattice ℝ L] (v : Fin n → Plane)
  (b : Module.Basis (Fin 2) ℤ L)

/-- The dual-lattice point `ξ_p` of the basis `b`. -/
noncomputable def xi (p : ℤ × ℤ) : Plane :=
  dualVec ((b 0 : L) : Plane) ((b 1 : L) : Plane) (p.1 : ℝ) (p.2 : ℝ)

/-- The structure factor `S(ξ_p) = Σ_i e^{2πi⟨ξ_p, v_i⟩}`. -/
noncomputable def Sfac (p : ℤ × ℤ) : ℂ :=
  ∑ i, Complex.exp (2 * π * Complex.I * ((inner ℝ (xi L b p) (v i) : ℝ) : ℂ))

/-- The paper's `T = (1/n²) Σ_{ξ ∈ L* \ {0}} f̂(ξ) |S(ξ)|²` (dual lattice indexed by `ℤ²` through `b`). -/
noncomputable def Tpaper (fh : Plane → ℝ) : ℝ :=
  (1 / (n : ℝ) ^ 2) * ∑' p : ℤ × ℤ, if p = 0 then 0 else fh (xi L b p) * Complex.normSq (Sfac L v b p)

/-- **Shifted Poisson summation for the pair `(f, f̂)` on `L`**, in coordinates of `b`:
`Σ_{l ∈ L} f(c + l) = (1/covol L) Σ_{ξ ∈ L*} f̂(ξ) e^{2πi⟨ξ,c⟩}` with the needed summabilities. A hypothesis here; Round 3 only
proves the algebra that consumes it. -/
def ShiftedPoisson (f fh : Plane → ℝ) : Prop :=
  (∀ c : Plane, Summable fun l : L => f (c + (l : Plane))) ∧
  (∀ c : Plane, Summable fun p : ℤ × ℤ =>
    (fh (xi L b p) : ℂ) * Complex.exp (2 * π * Complex.I * ((inner ℝ (xi L b p) c : ℝ) : ℂ))) ∧
  ∀ c : Plane, ((∑' l : L, f (c + (l : Plane)) : ℝ) : ℂ) =
    ((1 / ZLattice.covolume L : ℝ) : ℂ) * ∑' p : ℤ × ℤ,
      (fh (xi L b p) : ℂ) * Complex.exp (2 * π * Complex.I * ((inner ℝ (xi L b p) c : ℝ) : ℂ))

theorem xi_zero : xi L b 0 = 0 := by
  simp [xi, dualVec]

theorem Sfac_zero : Sfac L v b 0 = n := by
  simp [Sfac, xi_zero]

/-- Core algebra of eq. (14), purely in terms of real numbers. -/
theorem deficit_core [NeZero n] (hv : ∀ i j, v i - v j ∈ L → i = j) (hcov : ZLattice.covolume L = n)
    (f fh G : Plane → ℝ) (hP : ShiftedPoisson L b f fh)
    (hG : Summable fun p : PairIdx L v => G ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)))
    (EAval : ℝ) (hA : EAval = fh 0 - f 0) :
    (1 / (n : ℝ)) * ∑' p : PairIdx L v, G ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) - EAval =
      (1 / (n : ℝ)) * ∑' p : PairIdx L v,
        (G ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) - f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane))) +
      Tpaper L v b fh ∧
    Summable fun p : PairIdx L v =>
      (G ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) - f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane))) := by
  obtain ⟨hs1, hs2, hpo⟩ := hP
  have hn : (0 : ℝ) < n := by exact_mod_cast Nat.pos_of_ne_zero (NeZero.ne n)
  obtain ⟨hsumf, hall⟩ := tsum_pairIdx_add L v hv f hs1
  set All : ℝ := ∑ i, ∑ j, ∑' l : L, f ((v i - v j) + (l : Plane)) with hAll
  -- the complex term and its sum over (i, j)
  set term : ℤ × ℤ → Plane → ℂ := fun p c =>
    (fh (xi L b p) : ℂ) * Complex.exp (2 * π * Complex.I * ((inner ℝ (xi L b p) c : ℝ) : ℂ)) with hterm
  have hg : ∀ p : ℤ × ℤ, ∑ i, ∑ j, term p (v i - v j) = ((fh (xi L b p) * Complex.normSq (Sfac L v b p) : ℝ) : ℂ) := by
    intro p
    simp only [hterm, ← Finset.mul_sum]
    rw [sum_pair_exp v (xi L b p)]
    push_cast
    rfl
  have hgs : Summable fun p : ℤ × ℤ => ((fh (xi L b p) * Complex.normSq (Sfac L v b p) : ℝ) : ℂ) := by
    have : Summable fun p : ℤ × ℤ => ∑ i, ∑ j, term p (v i - v j) :=
      summable_sum fun i _ => summable_sum fun j _ => hs2 (v i - v j)
    exact this.congr hg
  have hgr : Summable fun p : ℤ × ℤ => fh (xi L b p) * Complex.normSq (Sfac L v b p) :=
    Complex.summable_ofReal.1 hgs
  have hsumg : ∑' p : ℤ × ℤ, fh (xi L b p) * Complex.normSq (Sfac L v b p) = (n : ℝ) * All := by
    apply Complex.ofReal_injective
    rw [Complex.ofReal_tsum]
    have h1 : ∑' p : ℤ × ℤ, ((fh (xi L b p) * Complex.normSq (Sfac L v b p) : ℝ) : ℂ) =
        ∑' p : ℤ × ℤ, ∑ i, ∑ j, term p (v i - v j) := tsum_congr fun p => (hg p).symm
    rw [h1, Summable.tsum_finsetSum (fun i _ => summable_sum fun j _ => hs2 (v i - v j))]
    rw [Finset.sum_congr rfl (fun i _ => Summable.tsum_finsetSum (fun j _ => hs2 (v i - v j)))]
    have h2 : ∀ i j, ∑' p : ℤ × ℤ, term p (v i - v j) = (n : ℂ) * ((∑' l : L, f ((v i - v j) + (l : Plane)) : ℝ) : ℂ) := by
      intro i j
      have := hpo (v i - v j)
      rw [hcov] at this
      have hn0 : (n : ℂ) ≠ 0 := by exact_mod_cast hn.ne'
      rw [this]; push_cast; field_simp
      rfl
    rw [hAll, Complex.ofReal_mul, Complex.ofReal_natCast, Complex.ofReal_sum, Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Complex.ofReal_sum, Finset.mul_sum]
    exact Finset.sum_congr rfl fun j _ => h2 i j
  have hzero := hgr.tsum_eq_add_tsum_ite 0
  rw [Sfac_zero, xi_zero] at hzero
  have hT : Tpaper L v b fh = All / n - fh 0 := by
    unfold Tpaper
    have : ∑' p : ℤ × ℤ, (if p = 0 then 0 else fh (xi L b p) * Complex.normSq (Sfac L v b p)) =
        (n : ℝ) * All - fh 0 * (n : ℝ) ^ 2 := by
      have h0 : fh 0 * Complex.normSq (n : ℂ) = fh 0 * (n : ℝ) ^ 2 := by
        simp [Complex.normSq_natCast, sq]
      rw [hsumg, h0] at hzero
      linarith
    rw [this]
    field_simp
  have hsplit : (1 / (n : ℝ)) * ∑' p : PairIdx L v,
        (G ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) - f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane))) =
      (1 / (n : ℝ)) * ∑' p : PairIdx L v, G ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) -
        (1 / (n : ℝ)) * ∑' p : PairIdx L v, f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) := by
    rw [hG.tsum_sub hsumf]; ring
  refine ⟨?_, hG.sub hsumf⟩
  rw [hsplit, hT, hA]
  have : ∑' p : PairIdx L v, f ((v p.1.1.1 - v p.1.1.2) + (p.1.2 : Plane)) = All - n * f 0 := by
    linarith
  rw [this]
  field_simp
  ring

end core

end TriangularPeriodic.Poisson2

#print axioms TriangularPeriodic.Poisson2.sum_pair_exp
#print axioms TriangularPeriodic.Poisson2.tsum_pairIdx_add
#print axioms TriangularPeriodic.Poisson2.deficit_core
