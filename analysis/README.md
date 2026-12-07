# Manuscript Analysis & Reproducibility Suite

All quantitative statistics, systems-biology audits, manuscript consistency checks, and publication figures for *Agentic deep genome reduction in Escherichia coli* live in this directory and import the shared, hash-verifying loader [`paper_data.py`](paper_data.py) backed by [`../data/`](../data/).

## Shared Loader & Notebooks (Saved with Rich Outputs)

- **[`paper_data.py`](paper_data.py)**: Shared data loader, `SHA-256` genotype verifier (`deletion_set_sha256` over sorted `NC_000913.3` `b`-numbers), statistical power helpers, and dynamic generator for Supplemental Tables S1–S4.
- **[`statistical_analysis.ipynb`](statistical_analysis.ipynb)**: Displays the 14-campaign provenance ledger and reproduces Wilson score 95% CIs, parametric and non-parametric depth summaries, cut efficiency checks, two-sided hypothesis tests (Fisher's exact, Mann–Whitney *U*, Kruskal–Wallis), exact unconditional Fisher & 50,000-trial Monte Carlo MWU power curves, and `84`-genome size-window accounting (`Tables S1–S3`).
- **[`systems_biology.ipynb`](systems_biology.ipynb)**: Audits `E. coli` K-12 (`4,290`) and functional-panel (`vEcoli` `1,915`, `iML1515` `1,513`, `EMine-737` `1,197`) coverage, clean Phase 2 survivor unions (`n = 16`, `3,443` deleted coding genes) vs. study-wide survivors (`n = 64`, `3,630`), pairwise Jaccard overlaps, the curated 28-gene mechanistic panel (`Table S4`), Complex I (`nuoA–nuoN`) subunit erosion, and late-cycle birth-mass trajectories.
- **[`figures.ipynb`](figures.ipynb)**: Generates Figures 1–6 into [`../figures/`](../figures/) (`300` DPI PNG + vector PDF) directly from `paper_data.py` with inline previews saved in the notebook.

## Automated Manuscript Verification

```bash
python3 analysis/verify_manuscript.py
```

Verifies every `genotypes.jsonl` `SHA-256` hash against `evaluated_runs.csv`, validates all statistical and *Cell Systems* formatting limits on [`../draft.md`](../draft.md), and writes Supplemental Tables S1–S4 into [`../data/tables/`](../data/tables/).
