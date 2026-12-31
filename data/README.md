# data/

Audit receipts and machine-readable records from the 2026-09-01 audit and
subsequent parser corrections.

| File | Contents |
|------|----------|
| `audit_report.json` | Machine-readable audit: SHA-256 inventory, declaration/axiom/sorry counts, per-problem verdicts, headline |
| `audit_facts.json` | Registry-backed measured facts (used by the template evidence registry to support manuscript numbers) |
| `BUILD_RECEIPT.md` | Independent Lean kernel reproduction receipt (toolchain, mathlib pin, build/axiom output verbatim) |
| `STATEMENT_EVIDENCE.md` | Per-problem file:line gap analysis |

The [facts registry](audit_facts.json) records the current counts in
`package_inventory.declaration_counts_by_file` and the total in
`package_inventory.declaration_count`. The current parser counts 38
declarations in `Millennium.lean` and 9 in `Tower.lean`, for 47 in all.
The [manuscript claim ledger](../docs/manuscript/claim_ledger.yaml) cites
these measurements. The dated `historical_declaration_scan` preserves the
original 32 and 9 counts and total of 41. That rule counted declaration
keywords only in column one, missing the six modifier-prefixed headers.

Check the counts against the original ZIP using the [inventory helper](../scripts/refresh_declaration_facts.py).
Add `--write` to refresh stale counts after reviewing the archive hashes and
the recorded report. The helper leaves the dated scan and other facts intact.

```sh
uv run --locked python scripts/refresh_declaration_facts.py
```

The checked-in `audit_report.json` records the original published archive. Write
a fresh report to a separate path so the recorded report is preserved:

```sh
uv run --locked python scripts/run_audit.py --output output/current-audit-report.json
```
