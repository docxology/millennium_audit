# Reproducibility of this audit

Run the source audit, archival quotation check and native tests from the
repository root. The report goes to a local output file.

```sh
uv sync --locked
uv run --locked python scripts/run_audit.py --output output/current-audit-report.json
uv run --locked python scripts/check_quotations.py
uv run --locked pytest
```

The [historical Lean build receipt](https://github.com/docxology/millennium_audit/blob/main/data/BUILD_RECEIPT.md)
records the build and axiom footprints for the original archive and its pinned dependencies.
The current working package has its own toolchain metadata. The
[reproduction guide](https://github.com/docxology/millennium_audit/blob/main/docs/reproduce.md)
documents source verification and the pinned manuscript build.

The [findings index](https://github.com/docxology/millennium_audit/blob/main/docs/audit/00_INDEX.md)
records both quotation checks (259 matches in the original pass and 292
including the 2026-09-04 rebuttal pass) and the review receipts.

## Published record

The [version 1.0.0 Zenodo deposit](https://doi.org/10.5281/zenodo.22243473)
contains the original report and evidence for findings F01-F14. The
[author site](https://danielarifriedman.com/papers/2026_MillenniumAudit/) also
offers the original report. The maintained repository includes the later
rebuttal findings F15-F22 and provides commands to render the current source.
