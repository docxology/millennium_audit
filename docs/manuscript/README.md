# manuscript/

Maintained manuscript source with [configuration](config.yaml) and
[bibliography](references.bib). Follow the [pinned render commands](../reproduce.md#render-the-manuscript)
with [Template at revision `87704fe`](https://github.com/docxology/template/tree/87704feae0a4490ef7dad9c931d268e8c30273c2).

| Section | Contents |
|---------|----------|
| [Abstract](00_abstract.md) | Verdict summary |
| [Introduction](01_introduction.md) | Claim, scope and fairness commitments |
| [Methodology](02_methodology.md) | Artifacts, kernel reproduction, statement audit and verification |
| [Results](03_results.md) | Kernel findings, tower and per-problem verdicts |
| [Conclusion](04_conclusion.md) | Lessons for auditing formal proofs |
| [Reproducibility](05_reproducibility.md) | Source checks, historical Lean receipt and publication routes |
| [Scope and related work](06_scope_and_related_work.md) | Audit boundaries and related formalization efforts |
| [Epistemic status](07_epistemic_status.md) | Completed checks and disclosed limits |

Build the PDF and HTML in the detached render worktree. The
[publication guide](../publication.md) links to the original report and its
citation.

## Repository-standard render path

`docs/manuscript/config.yaml` lists the canonical ordered section `files` for the docxology public-repository standard. Validate and render an offline Markdown/HTML edition with `python scripts/render_manuscript.py --root . --validate-only` and `python scripts/render_manuscript.py --root . --formats md,html`; rendered output and `render_manifest.json` go to `output/manuscript/` and are regenerable.
The token-free sections listed in `docs/manuscript/config.yaml` render offline with `python scripts/render_manuscript.py --root . --formats md,html`; full PDF/HTML reproduction from the Zenodo archive is documented in `docs/reproduce.md`.

