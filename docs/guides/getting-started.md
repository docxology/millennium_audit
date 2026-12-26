# Getting started — millennium_audit

Python >= 3.11 with `pytest` for tests and `pyyaml` for the standard scripts. GitHub Actions is disabled for this repository (issue #36); run the gates locally.

## Repository layout

- `docs/` — documentation, guides, manuscript, API notes, release notes
- `tests/` — test suite
- `.github/workflows/` — continuous integration
- stack manifest: `pyproject.toml`

## First checks

```bash
python -m pytest -q
python scripts/check_versioning.py --root .
python scripts/render_manuscript.py --root . --validate-only
```

See [../verification.md](../verification.md) for what each command proves and
[../repository-standard.md](../repository-standard.md) for the standard.
