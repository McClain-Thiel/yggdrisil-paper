# Data Lineage & Ledger (`yggdrisil-paper`)

This directory stores the normalized, hash-verified provenance ledger (`provenance/`), minimal canonical biological inputs (`source/`), and generated *Cell Systems* Supplemental Tables (`tables/`). Every genotype in `source/genotypes.jsonl` is keyed by `state_id` and cryptographically verified (`SHA-256` over compact sorted JSON `b`-numbers from `NC_000913.3`) against `provenance/evaluated_runs.csv`.

## Study Lineage Diagram

```mermaid
flowchart TD
    P1["Phase 1 Pilot from MS56 (893 -> 1,030 KOs)<br/>literature-ablation-pilot-20261103"]
    P2O["Phase 2 Agents orig5 (OpenRouter, n=15)<br/>search-replication-20261109"]
    P2R["Crash Repair orig5 Live lit 103,461,587<br/>search-crash-repair-20261116"]
    P2E["Phase 2 Agents exp5 (Amazon Bedrock, n=15)<br/>search-expansion-bedrock-20261201-v4"]
    BL100["100-cand Baselines (Blind block n=10, Minesweeper n=20)<br/>deletion-baselines-20261106 / informed-baselines-100-20261116"]
    BL2K["2,000-cand Baselines (Unattended n=40 & <=1,720 checkpoints n=30)<br/>baseline-depth-extension-20261110 / informed-baselines-2000-20261116"]
    VAL["Held-Out 3-Seed vEcoli Whole-Cell Validations<br/>vecoli-depth-matched-20261111, vecoli-informed-baselines-20261116,<br/>vecoli-depth-panel-20261117, vecoli-informed-depth-five-20261117,<br/>vecoli-bedrock-expansion-20261201, vecoli-crash-repair-finalists-20261206"]
    NORM["Normalized Paper Ledger<br/>data/provenance/ + data/source/"]
    OUT["Executed Analysis & Paper Assets<br/>analysis/*.ipynb + verify_manuscript.py -> data/tables/ + figures/"]

    P1 --> P2O --> P2R --> VAL
    P1 --> P2E --> VAL
    P1 --> BL100 --> VAL
    P1 --> BL2K --> VAL
    VAL --> NORM --> OUT
```

## Directory Layout

### 1. Provenance Ledgers (`provenance/`)
- [`provenance/campaigns.csv`](provenance/campaigns.csv) (`14` rows): maps every Phase 1 and Phase 2 search, crash-repair, and held-out `vEcoli` campaign (`campaign_id`, `date`, `phase`, `role`, `cohort`, `n_units`) to its private AWS S3 prefix, primary verified artifact URI and `SHA-256`, and CoreWeave W&B URL.
- [`provenance/evaluated_runs.csv`](provenance/evaluated_runs.csv) (`132` rows): one row per evaluated search or control unit across `control` (`2`), `phase2_agent` (`30`), `100_candidate_block` (`10`), `100_candidate_minesweeper` (`20`), `stopped_le_1720` (`30`), and `unattended_no_ceiling` (`40`), linking `run_id`, `search_campaign_id`, `vecoli_campaign_id`, `state_id`, `deletion_set_sha256`, `fba_growth`, `deleted_genes`, replicate divisions (`divs_s101`, `divs_s211`, `divs_s307`), `survived_20`, `unassisted_survived_20`, and `solver_recoveries`.

### 2. Canonical Source Inputs (`source/`)
- [`source/k12_gene_annotations.csv`](source/k12_gene_annotations.csv) (`4,290` rows): complete `E. coli` K-12 `NC_000913.3` coding-gene catalog (`b_number`, `symbol`, `description`, coordinates, `ecocyc_id`, `in_phase1_start_1030` = `1,030`, `in_iml1515_1513` = `1,513`, `in_vecoli_1915` = `1,915`, `in_emine_1197` = `1,197`, `vecoli_processes`, Tn-seq calls, M9 `ECiPKM`).
- [`source/genotypes.jsonl`](source/genotypes.jsonl) (`61` unique `state_id`s): compact newline-delimited JSON objects (`state_id`, `deletion_set_sha256`, `deletions`, `deleted_gene_ids`) for the `2` controls, `30` Phase 2 agent finalists, and all `30` `<=1,720`-stopped baselines.
- [`source/vecoli_trajectories.csv`](source/vecoli_trajectories.csv) (`186` rows): per-lineage `vEcoli` endpoints (`generations_completed`, `terminal_reason`, `solver_recoveries`, `birth_mass_last_over_first`) for all `6` control, `90` Phase 2 agent, and all `90` `<=1,720`-stopped baseline lineages.
- [`source/size_window_strata.csv`](source/size_window_strata.csv) (`25` rows): `(method, deletion_window)` summary panel across the `84` deduplicated genotypes (`87` observations).
- [`source/study_constants.json`](source/study_constants.json): published benchmarks (`MS56`, `DGF-298`, `EMine-737`), deduplicated size-window panel totals (`84` genotypes, `252` candidate lineages, `2,088` candidate divisions, `2,208` total divisions), study-wide survivor census (`201` evaluated, `64` unassisted 20-div survivors, `3,630` union deletions), and the curated 28-gene `Table S4` gene sets.

### 3. Derived Supplemental Tables (`tables/`)
Generated deterministically by [`../analysis/verify_manuscript.py`](../analysis/verify_manuscript.py) and [`../analysis/statistical_analysis.ipynb`](../analysis/statistical_analysis.ipynb) / [`../analysis/systems_biology.ipynb`](../analysis/systems_biology.ipynb):
- [`tables/table_s1_phase2_agents.csv`](tables/table_s1_phase2_agents.csv) (`30` Phase 2 agent finalists)
- [`tables/table_s2_phase2_baselines.csv`](tables/table_s2_phase2_baselines.csv) (`14` baseline cohorts with Wilson 95% CIs)
- [`tables/table_s3_size_window_panel.csv`](tables/table_s3_size_window_panel.csv) (`25` method-by-window cells across `84` unique genotypes)
- [`tables/table_s4_mechanistic_gene_panels.csv`](tables/table_s4_mechanistic_gene_panels.csv) (`28` mechanistic loci: `16` surviving Phase 2 agents vs. `18` failing stopped baselines)
- [Table S5](tables/table_s5_class_enrichment.csv) reports functional-class enrichment across the 16 surviving Phase 2 designs.

## Protocol Edge-Case Notes
1. **Repaired `orig5` Live Literature Runs (`seeds 103, 461, 587`):** Resumed from frozen SQLite/ADK checkpoints in `search-crash-repair-20261116` (`91`, `56`, and `49` candidates) and validated under the unified strict numerical `vEcoli` policy in `vecoli-crash-repair-finalists-20261206` (`2/3/3`, `8/5/6`, and `20/20/20` divisions, `0` solver recoveries).
2. **LP-Assisted Stopped Baseline (`greedy_block_annotated_safe`, `seed 59`):** Completes `20/20/20` divisions with `1` `GLP_OPT` simplex fallback (`survived_20 = True`, `unassisted_survived_20 = False`, `solver_recoveries = 1`). Statistical tests report both raw (`2/30`, `2/20`) and unassisted (`1/30`, `1/20`) baseline counts.
