# Millennium_Audit - Agent Notes

Layer 2 project: audit logic in src/ (no cross-project imports), thin
orchestrator in scripts/run_audit.py, real-data tests in tests/. The audited
archive anchors the published findings. The tracked package/MillenniumLean/
working copy supplies the source runner and tests. Preserve both and record
source revisions and line positions with each audit conclusion.

## Editing and verification

- See the [documentation rules](docs/AGENTS.md), [API guidance](docs/api/AGENTS.md),
  and [source](src/AGENTS.md), [scripts](scripts/AGENTS.md), and
  [tests](tests/AGENTS.md) rules for the files you edit.
- Use the [locked verification commands](docs/reproduce.md#source-checks).
  Pass an explicit separate report path for fresh runs and preserve the
  recorded report and [historical Lean build receipt](data/BUILD_RECEIPT.md).
- For manuscript changes, run both Template stages in the
  [pinned render instructions](docs/reproduce.md#render-the-manuscript) and
  leave the checked-in publication PDF in place.
