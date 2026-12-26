# Testing — millennium_audit

## Main test command

```bash
python -m pytest -q
```

`python -m pytest -q` runs `tests/test_audit.py` against the tracked audit report and package snapshot. The workflow in `.github/workflows/ci.yml` defines the same gate for when Actions is enabled; it is not currently runnable remotely.



## Repository-standard test

`tests/test_repository_standard.py` reads real tracked files and verifies the
required standard surfaces, manuscript section contract (no unresolved
placeholders), version consistency across manifests/citation/changelog, and
README/CI/docs presence. Run it with:

```bash
python -m pytest --noconftest tests/test_repository_standard.py -q
```

CI in `.github/workflows/` invokes this test in a `compliance` job alongside
version, manuscript, and API-doc checks.
