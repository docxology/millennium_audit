# Results

## Kernel hygiene: confirmed (F01)

Independently reproduced: clean build (exit 0), zero live `sorry`, zero
project axioms, and the six axiom footprints byte-identical to the package's
committed receipt - e.g. `Millennium.riemannHypothesis_of_selfAdjoint_correspondence
depends on axioms: [propext, Classical.choice, Quot.sound]`, and
`Millennium.hodge_kunneth depends on axioms: [propext]`.

## The tower: one trivial invariant under five names (F02)

Tower.lean:11 defines `declInv (n : Nat) : Prop := 0 < n + 1`; Tower.lean:12
grounds it in `Nat.succ_pos 0`; Tower.lean:15-16 builds `universal` as plain
induction. The theorems named `hodge`, `bsd`, and `navier_stokes`
(Millennium.lean:88-93), the five Tower wrappers (:17-21), and
`poincare_control` (:26) each take an induction-step premise. Their shared
conclusion is `forall n : N, 0 < n + 1`. None of those types mentions a
Hodge class, elliptic curve, PDE or complexity class.

## Per-problem verdicts

1. **Riemann (F07).** `riemannHypothesis_of_selfAdjoint_correspondence`
   (Millennium.lean:70-79) is a correct 5-tactic proof of
   (self-adjoint D with the Hilbert-Polya correspondence corr) ->
   RiemannHypothesis. The premise `corr` asserts, for every nontrivial zeta
   zero, exactly the spectral-location fact whose construction is the open
   problem. No D or corr term is provided. CONDITIONAL_IMPLICATION.
2. **Yang-Mills (F04).** `yang_mills_gap` (Millennium.lean:84) derives $0 < m$
   from $0 < c$ and $m = c$ by substitution over real numbers. The existence
   of a gauge theory remains unproved. CONDITIONAL_IMPLICATION.
3. **Navier-Stokes (F05).** `ns_official` (Millennium.lean:254-264) defines a
   global smoothness proposition using mathlib analysis objects, Schwartz
   decay of the initial field and velocity uniqueness. The theorem named
   `navier_stokes` concludes the tower invariant. DEFINITION_ONLY.
4. **Hodge (F03).** `hodge_kunneth : conv [1,1,1,1] [1,1,1] =
   [1,2,3,3,2,1] := by decide` (Millennium.lean:45): a Hodge-diamond list
   computation for CP3 x CP2. The conjecture quantifies over all smooth
   projective varieties and concerns algebraicity of (p,p) classes; no
   variety, cohomology, or cycle object appears in any type.
   OFF_TOPIC_THEOREM.
5. **BSD (F06).** `bsd_official` (Millennium.lean:209-211) defines a proposition
   combining curve rank and the order of vanishing of a supplied function.
   Its body leaves the elliptic $L$-series identity `_hL` unused. The archive
   supplies no rank-equality proof and omits the leading-coefficient formula.
   DEFINITION_ONLY.
6. **P vs NP (F08).** `P_neq_NP_of_proof_lower_bound` (Millennium.lean:324-333)
   derives a contradiction from the assumed superpolynomial lower bound and
   the assumed bridge from `inP` to polynomial-size refutations.
   `NPcomplete` is an uninterpreted interface field. The archive supplies no
   instance tying the bridge to standard complexity classes.
   CONDITIONAL_IMPLICATION.

## Cross-cutting findings

- **audit.py category error (F09).** The package's committed audit labels
  defs of open problems "CLOSED (no premise in the type)"; its premise
  detector works by binder NAME (h-prefix, corr/bridge/step) and silently
  counts unproved hypotheses like `size` as "data".
- **Axiom-footprint rhetoric (F10).** PROOF_CERTIFICATE.md:37-38 claims
  smuggled premises "would appear here as an extra axiom. It does not."
  False as an argument: premises are binder types, invisible to
  `#print axioms`. The conditional finals themselves are the counterexample.
- **Poincare "positive control" (F11).** The control's type is the same
  tautology `0 < n + 1`; a control that cannot fail validates nothing. No
  negative control exists.
- **Toy-but-true cluster (F12).** Klein ZMod-12 torsion and `2 < sqrt 5` are
  true and kernel-checked; the Clay-relevant objects live only in comments.
- **Genuine content (F13).** Small theorems include trivial zeta zeros,
  Hermitian spectrum reality, twisted-Laplacian bounds and discrete-gap
  convergence. The archive also defines propositions using mathlib objects.
- **External record (F14).** Third-party coverage of the companion paper's
  quantum-computing claims provides context.
