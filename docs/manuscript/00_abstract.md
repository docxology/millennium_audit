# Abstract

This report audits the MillenniumLean package (AIX Global, Inc., Zenodo
DOI 10.5281/zenodo.22226553), which claims complete kernel-checked Lean 4
proofs of the six remaining Clay Millennium Problems. We read the ten files
in the original archive, reproduced the kernel checks with Lean 4.34.0-rc1
and mathlib revision d0be1efe9a, and compared the claimed final declarations
with the official Clay problem statements.

The original audit reproduced the clean build and the recorded axiom
footprints, with zero live `sorry` and zero project axioms. The Riemann and
P vs NP theorems depend on unproved premises. The Yang-Mills theorem transfers
positivity across an assumed equality of real numbers. The Navier-Stokes and
BSD entries are definitions of propositions, and the Hodge theorem is a list
identity. The universalization tower concludes that $0 < n + 1$ for all
natural numbers. The reviewed archive resolves none of the six problems.

**Publication.** The [Zenodo deposit](https://doi.org/10.5281/zenodo.22243473)
contains the original report and evidence for findings F01-F14. The
[maintained findings index](https://github.com/docxology/millennium_audit/blob/main/docs/audit/00_INDEX.md)
also includes F15-F22 from the 2026-09-04 rebuttal pass. Each finding records
the source quotation, probe and verdict.
