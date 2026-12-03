# Conclusion

The build receipt confirms the kernel checks for the MillenniumLean archive.
The accepted declarations include a tower invariant, elementary identities,
definitions of propositions and conditional implications. The statement
audit identifies the remaining proof obligations for each headline claim.

Three lessons generalize beyond this package.

1. **Axiom footprints audit trust, not content.** `#print axioms` catches
   `sorryAx` and project axioms; it cannot see unproved premises, which live
   in binder types. Any "0 axioms" receipt must be paired with a
   statement-level audit of what the theorems say.
2. **Positive controls need failure modes.** A control that certifies
   `0 < n + 1` alongside "Perelman's theorem" tests nothing.
3. **Defining an open problem in a proof assistant is zero evidence.** The
   kernel will happily check the definition forever.

The audited archive leaves each of the six Clay problems unresolved. This
conclusion follows from the archived theorem types.
