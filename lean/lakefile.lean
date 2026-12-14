import Lake
open Lake DSL

package «frustrated-optimality» where

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "85e3a25e006c35636f0e53b0e9296caca2685bc0"

@[default_target]
lean_lib FrustratedOptimality where
