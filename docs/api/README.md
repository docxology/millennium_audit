# Millennium Audit interfaces

The repository exposes two source-check commands. Its Python modules are
local implementation interfaces used by those commands and the tests. The
[project configuration](../../pyproject.toml) declares no installed console
entry point or network service.

## Commands

| Script | Input and effect |
| --- | --- |
| [`scripts/run_audit.py [PACKAGE] [--output PATH]`](../../scripts/run_audit.py) | Reads a directory, defaulting to the tracked `package/MillenniumLean/`. It inventories the top-level package files, scans `Millennium.lean` and `Tower.lean`, prints a summary, and writes one JSON report. With the tracked directory and no output option it replaces `data/audit_report.json`. With an alternate directory it defaults to `output/alternate-audit-report.json` and rejects the reference report path. The parent directory is created and the report is replaced atomically. |
| [`scripts/check_quotations.py [FINDINGS_DIR] [SOURCE]`](../../scripts/check_quotations.py) | Reads Markdown at the top level of `docs/audit/` by default and checks supported blockquote forms against the original ZIP by default. `SOURCE` may be a UTF-8 source ZIP or directory. It prints counts and any mismatches, with exit status 1 for mismatches and 0 when every selected quotation matches. |

For a fresh report, use the explicit output path in the
[reproduction guide](../reproduce.md#source-checks). A successful report write
returns 0, independent of the mathematical verdict. Argparse rejects an
alternate input that targets the reference report. Read or parse errors
can terminate either script.

The quotation checker binds each quote block to the package source file named in
its adjacent attribution (for example `Millennium.lean:205-211:` or
`(README.md:121-124.)`). Numbered excerpts must match the stated line in that
file; sufficiently long bare excerpts without ellipses must appear as
substrings in it. A block with no recognized source attribution fails. This
checks textual agreement for the recognized forms. Published file attribution
and the separate paper quotations in the rebuttal pass are documented in the
[findings index](../audit/00_INDEX.md).

## Declaration inventory

Run [`scripts/refresh_declaration_facts.py`](../../scripts/refresh_declaration_facts.py)
to check the [facts registry](../../data/audit_facts.json) against the archived
sources. It exits 0 when the counts agree and 1 for a stale registry. With
`--write` it refreshes current counts atomically, keeping the dated session
measurement separate. A mismatch with the recorded source hashes or the
report total stops the refresh before it writes. See the [data guide](../../data/README.md).

## Report JSON

The [recorded report](../../data/audit_report.json) provides a concrete
example of the format written by `run_audit.py`.

| Field | Value |
| --- | --- |
| `inventory` | Object keyed by package filename with `sha256`, `lines`, and `bytes` per file. The hash and `bytes` value use the raw file bytes. `lines` counts logical lines in the decoded file text (empty files count 0; an unterminated final line counts 1). |
| `declarations`, `project_axioms`, `sorries` | Text-scan declaration count (including legal modifier- and attribute-prefixed declarations), explicit axiom names, and count of lines containing a `sorry` token across the two Lean sources. |
| `verdicts` | Ordered records with `problem`, `claimed_theorem`, `kind`, `premises`, `verdict`, and `resolves_clay`. `kind` is the source declaration kind and `premises` lists recognized premise binder names. |
| `headline` | The audit's maintained headline from `VERDICTS`. Interpret it against the reviewed material. |

The report has no schema version. For alternate directories, compare only the
specific fields and inputs that were reviewed. The classifier is fixed to
the package's named claims and the headline is retained prose.

## Local Python interfaces

| Source | Interface |
| --- | --- |
| [`evidence.py`](../../src/evidence.py) | `EvidenceStore(pkg_dir)` inventories immediate files and records their SHA-256 hashes. `file_names()`, `sha256(name)`, `read(name)`, `hashes_json()`, and `inventory()` expose that inventory or read file text. A missing package directory raises `FileNotFoundError`. |
| [`lean_parser.py`](../../src/lean_parser.py) | `extract_declaration_names(text)`, `extract_axioms(text)`, and `extract_sorries(text)` scan Lean text. `parse_declaration_binder_names(text, decl_name)` returns the kind, recognized binder names and a premise/data split for a matching declaration. `extract_final_theorems(text, finals)` maps problem keys to the corresponding declaration facts when the expected declarations are present. |
| [`statement_audit.py`](../../src/statement_audit.py) | `StatementAuditor(clay_statements, parser).audit(millennium_lean_text)` applies the fixed `FINALS` table and returns `ProblemVerdict` records with the declaration kind, premise list, classification, reasoning, and supporting notes. |
| [`clay_statements.py`](../../src/clay_statements.py), [`verdicts.py`](../../src/verdicts.py) | `ClayStatement` and `CLAY_STATEMENTS` are maintained summaries and reviewed gaps. `VERDICTS`, `TOWER_INV_QUOTE`, and `TOWER_UNIVERSAL_QUOTE` are maintained audit text and excerpts. |

The parser uses text patterns and binder-name heuristics. It expects the
named declarations for the census. A missing named declaration is reported as
`NOT_FOUND` with `kind: null` and `found: false` rather than interrupting the
report. Use the [historical Lean build receipt](../../data/BUILD_RECEIPT.md)
for kernel execution evidence and the [per-problem findings](../audit/00_INDEX.md)
for the statement-level argument about the reviewed archive.
