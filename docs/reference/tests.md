# Verification

Run the locked test suite from the repository root.

    uv sync --locked
    uv run --locked pytest

The suite checks package files and the toolchain pin, scans the tracked Lean
source for sorry tokens and axiom headers, and counts declarations. It checks
the six statement verdicts, the cited tower declarations, the recorded JSON,
and alternate-output isolation. The quotation test exercises the checker on
the published archive.

The historical Lean compilation is documented in the
[build receipt](../../data/BUILD_RECEIPT.md). See the
[evidence package guide](evidence-package.md) for the inputs behind each check.
