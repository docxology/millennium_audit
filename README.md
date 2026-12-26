# Millennium_Audit

Forensic audit of the MillenniumLean package (AIX Global, Zenodo
[10.5281/zenodo.22226553](https://doi.org/10.5281/zenodo.22226553)) — a Lean 4
package claiming kernel-checked proofs of the six remaining Clay Millennium
Problems.

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.22243473-blue)](https://doi.org/10.5281/zenodo.22243473)

[Documentation](docs/README.md) · [Audit interfaces](docs/api/README.md) · [Reproduce the audit](docs/reproduce.md) · [Manuscript source](docs/manuscript/README.md)

**Verdict for the reviewed archive: it resolves none of the six problems.**
The published
[build receipt](data/BUILD_RECEIPT.md) records a clean build, zero live `sorry`
and zero project axioms for the reviewed archive. The Riemann and P vs NP
theorems depend on unproved premises. The Yang-Mills theorem transfers
positivity across an assumed equality of real numbers. The Navier-Stokes and
BSD entries define propositions, and the Hodge theorem is a list identity.
The universalization tower has conclusion `∀ n : ℕ, 0 < n + 1`.

## Repository layout

| Path | Contents |
|------|----------|
| `docs/audit/` | Original findings (F01-F14) and the later rebuttal pass (F15-F22), with their source and probe receipts |
| `docs/approach/` | Audit doctrine and method |
| `docs/manuscript/` | Maintained research manuscript |
| `MillenniumLean_ClayProof_20260901.zip` | Published package bytes used by the quotation check |
| `package/MillenniumLean/` | Tracked working copy for the source-audit runner and its tests |
| `src/`, `scripts/`, `tests/` | Audit logic, orchestrator and real-data tests |
| `data/` | Build receipt, statement evidence, machine-readable reports |

## Run the audit

```sh
uv sync --locked
uv run --locked python scripts/run_audit.py --output output/current-audit-report.json
uv run --locked python scripts/check_quotations.py
uv run --locked pytest
```

## Publication

- [Zenodo version 1.0.0](https://doi.org/10.5281/zenodo.22243473) contains the
  original report and evidence for findings F01-F14.
- The [maintained findings](docs/audit/00_INDEX.md) also include the rebuttal
  pass (F15-F22).
- **docxology site entry:** [danielarifriedman.com/papers/2026_MillenniumAudit](https://danielarifriedman.com/papers/2026_MillenniumAudit/)
- Audited package: [10.5281/zenodo.22226553](https://doi.org/10.5281/zenodo.22226553)
- Citation: see [docs/publication.md](docs/publication.md) · [CITATION.cff](CITATION.cff)

The [reproduction guide](docs/reproduce.md) covers source selection, the
Lean build receipt and clean Template rendering.

## License and citation

The audit is released under the MIT license (see [LICENSE](LICENSE)); cite it using [CITATION.cff](CITATION.cff). Run the local audit tests with `python -m pytest -q`; exact commands and expected evidence are recorded in [docs/verification.md](docs/verification.md).
