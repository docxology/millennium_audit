# API index — millennium_audit

The full interface description is in [README.md](README.md). This index maps
the two command entry points and the local Python modules they use.

| Unit | Location | Purpose |
| --- | --- | --- |
| Audit source checker | `scripts/run_audit.py [PACKAGE] [--output PATH]` | Inventory package files; scan declarations, axioms, and sorries; write `data/audit_report.json` |
| Quotation checker | `scripts/check_quotations.py [FINDINGS_DIR] [SOURCE]` | Verify quoted excerpts against the original package source/ZIP |
| Statements | `src/clay_statements.py` | The six Clay problem statements and metadata |
| Verdicts | `src/verdicts.py` | Maintained verdict records and headline |
| Lean parser | `src/lean_parser.py` | Lightweight Lean source scanning |
| Statement audit | `src/statement_audit.py` | Statement/verdict matching logic |
| Evidence | `src/evidence.py` | Evidence record helpers |
| Tests | `tests/test_audit.py`, `tests/test_repository_standard.py` | Audit and standard checks |
