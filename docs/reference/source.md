# src/

Importable Python modules for the audit of the retained package.

| Module | Role |
|--------|------|
| `evidence.py` | `EvidenceStore`: loads the package, SHA-256 inventory |
| `lean_parser.py` | Text scans for declarations, axiom headers and sorry tokens, plus binder parsing |
| `clay_statements.py` | Problem summaries, claimed declaration types, and reviewed gaps |
| `statement_audit.py` | Per-problem classification from recognized declarations and explicit premises |
| `verdicts.py` | Headline, tower, external, and epistemic verdict records |

See the [development backlog](../development/backlog.md) for the source scanner
and classifier limits tracked by the project.
