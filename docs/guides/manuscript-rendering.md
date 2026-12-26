# Manuscript rendering — millennium_audit

The token-free sections listed in `docs/manuscript/config.yaml` render offline with `python scripts/render_manuscript.py --root . --formats md,html`; full PDF/HTML reproduction from the Zenodo archive is documented in `docs/reproduce.md`.

## Commands

```bash
python scripts/render_manuscript.py --root . --validate-only
python scripts/render_manuscript.py --root . --formats md,html
python scripts/render_manuscript.py --root . --check
```

- `--validate-only` checks `config.yaml` metadata, the non-empty ordered
  `files` list, and that every listed section exists inside
  `docs/manuscript/` with no `{{token}}` or `<<TOKEN>>` placeholders.
- Rendering writes `output/manuscript/_combined_manuscript.md`,
  `output/manuscript/manuscript.html`, and a deterministic
  `output/manuscript/render_manifest.json` with SHA-256 digests. The output
  directory is regenerable and normally ignored by git.
- `--check` fails when sources or rendered outputs differ from the manifest.
