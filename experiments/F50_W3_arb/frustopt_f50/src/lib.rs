//! frustopt: a frustrated-optimization solver with dual-scale evaluation.
//!
//! Layers (as proposed for the Numerica line, evolving rusty-SUNDIALS):
//! * Solve: `frustration` (inner minima m_alpha, frustration profile, minimax index Phi).
//! * Certify: not yet; every number is floating point (Tier X). The dual-scale identity is used
//!   as a built-in consistency check (`lattice::tests::dual_scale_identity`).
//! * Audit: preregistration in `experiments/F7_dualscale_solver/PREREG.md`, fixed seeds,
//!   positive controls with known answers.

pub mod epstein;
pub mod frustration;
pub mod lattice;
pub mod linalg;
pub mod nm;
pub mod phase;
pub mod interval;
pub mod cert;
pub mod certa;
