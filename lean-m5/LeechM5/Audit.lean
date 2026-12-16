/-
  LeechM5/Audit.lean — prints the axioms of every theorem of the ten Leech modules built here
  (compiler-generated auxiliary names are counted but not listed), and one cross-check.
  Not part of the default targets. Written by an AI (Claude Code).
-/
import Lean.Elab.Command
import Lean.Util.CollectAxioms
import LeechM5.BridgeZero

open Lean Elab Command

/-- Sanity value through the bridge: 196560 vectors of norm 4 (the known kissing number). -/
example : TauCeti.leechLattice.representationNumber 4 = 196560 := by
  have h := FrustratedOptimality.Leech.leechCoeff_eq_representationNumber (m := 2) (by norm_num)
  rw [FrustratedOptimality.Leech.leechCoeff_small.2.1] at h
  norm_num at h
  exact_mod_cast h.symm

run_cmd do
  let env ← getEnv
  let ours := fun (m : Name) =>
    (`LeechM5).isPrefixOf m || (`FrustratedOptimality).isPrefixOf m
  let mut names : Array Name := #[]
  for (n, ci) in env.constants.toList do
    if let some i := env.getModuleIdxFor? n then
      if ours env.header.moduleNames[i.toNat]! then
        match ci with
        | .thmInfo _ => names := names.push n
        | .axiomInfo _ => logInfo m!"AXIOM DECLARED: {n}"
        | .opaqueInfo _ => logInfo m!"OPAQUE DECLARED: {n}"
        | _ => pure ()
  let allowed : List Name := [``propext, ``Classical.choice, ``Quot.sound]
  let mut bad : Nat := 0
  let mut listed : Nat := 0
  let mut out : String := ""
  for n in names.qsort (fun a b => a.toString < b.toString) do
    let ax ← liftCoreM <| collectAxioms n
    unless ax.all allowed.contains do
      bad := bad + 1
      out := out ++ s!"NOT ALLOWED in '{n}': {ax.toList}\n"
    unless n.isInternalDetail do
      listed := listed + 1
      out := out ++ s!"'{n}' depends on axioms: {(ax.qsort Name.lt).toList}\n"
  logInfo m!"{out}theorem constants: {names.size}; listed: {listed}; outside the allowed set: {bad}"
