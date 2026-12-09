# Agent instructions (`yggdrisil-paper`)

## Research notebook

The canonical research lab notebook for this project lives in `../yggdrisil-minimal-ecoli/lab-notebook/`. Load the `research-lab-notebook` skill before editing notebook records, claims, findings, or publication tracking, and run `validate-notebook.py` against `../yggdrisil-minimal-ecoli` after any notebook change.

## Manuscript and claim traceability

- [`draft.md`](draft.md) serves as the content-canonical manuscript for paper key `cell-systems-2026` (tracked in `../yggdrisil-minimal-ecoli/lab-notebook/PUBLICATION.md`).
- [`CLAIMS.md`](CLAIMS.md) in this repository is a read-side traceability view linking `draft.md` sections, figures, and `analysis/` checks back to the authoritative claim ledger in `../yggdrisil-minimal-ecoli/lab-notebook/CLAIMS.md`. Keep it synchronized whenever canonical claim statuses or scope wording change.
- Run `python3 analysis/verify_manuscript.py --no-write-tables` after any edits to `draft.md`, `data/`, or `analysis/`.
