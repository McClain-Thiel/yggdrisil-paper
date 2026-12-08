# Agentic deep genome reduction in *Escherichia coli*

**McClain Thiel and Chris P. Barnes**  
Department of Cell and Developmental Biology, University College London · Target journal: *Cell Systems*

---

## Summary

Deeply reducing a bacterial genome requires choosing thousands of gene knockouts across epistatic pathways where slow whole-cell simulators and costly wet-lab assays cannot be called inside an inner optimization loop. We built **Yggdrisil**, an open-source Python framework that couples language-model agents to a persistent SQLite directed acyclic graph (DAG), and evaluated its ability to streamline the 4,290 protein-coding genes of *Escherichia coli* K-12 MG1655 using only local bioinformatics tools and fast steady-state metabolic checks (`FBA` and `RBA`) during search. Holding the *E. coli* whole-cell model (`vEcoli`) strictly out of the search loop for 20-generation validation across three replicate seeds, Yggdrisil agents tested at most 100 candidate genomes per run yet cut up to **2,318 coding genes (54.0%)** and **43.7% of modeled whole-cell genes**, matching or exceeding prior whole-cell reduced-genome designs (`EMine-737`: 40.2% vs. 39.7% on shared modeled loci) with **zero whole-cell simulations during search or training**.

---

## Core Framework & Study Design

- **Persistent state-DAG architecture:** Every candidate genome is a canonical binary deletion vector across 4,290 `NC_000913.3` coding `b`-numbers. Equivalent deletion paths merge onto a single node, while failed attempts remain visible so a coordinator (**Navigator**) can steer around dead ends, backtrack to earlier ancestors, and direct an **Explorer** equipped with RefSeq, Choe et al. Tn-seq, `iML1515` metabolic-network, and KEGG pathway module tools.
- **Two-phase benchmark from a validated `1,030`-KO root:** Phase 1 advanced from wet-lab strain `MS56` (`893` coding KOs) by `137` validated agent deletions (`97.3%` pass rate) to a stable `1,030`-KO starting node (`99/112` KEGG modules intact). Phase 2 branched `n = 10` runs per arm (`30` total across OpenRouter [routed to DeepInfra `bf16`] and Amazon Bedrock; `Reasoning = low`, `Kimi K3.1 Pro`) across three information regimes (**no literature**, **precomputed Edison report**, and **live Europe PMC search**) against greedy, random, and Minesweeper baselines given `20x` more evaluations (`2,000` candidates).

---

## Key Quantitative Findings (`n = 10` Agents vs. `2,000`-Candidate Baselines)

| Comparison | Candidate budget / run | Mean deletions (range) | Mean `vEcoli` divisions | 20-division survival (3/3 seeds) |
| :--- | :--- | :--- | :--- | :--- |
| **Agent: no literature (`n = 10`)** | `100` | `1,823.9` (`1,445–2,318`) | `14.1` | **`6 / 10` (`60%`)** |
| **Agent: precomputed report (`n = 10`)** | `100` | `1,778.6` (`1,272–2,140`) | `12.4` | **`4 / 10` (`40%`)** |
| **Agent: live literature search (`n = 10`)** | `100` | `1,602.3` (`1,375–1,898`) | `14.8` | **`6 / 10` (`60%`)** |
| **Unattended Minesweeper / greedy (`n = 40`)** | `2,000` | `3,065.2–3,511.2` | `0.03–4.5` | **`0 / 40` (`0%`)**, `p = 5.9 × 10⁻⁸` |
| **Size-stopped baselines `≤ 1,720` KOs (`n = 30`)** | `2,000` | `1,652.0–1,714.0` | `0.5–6.3` | **`2 / 30` (`6.7%`)**, `p = 1.5 × 10⁻⁴` |

1. **Why fixed heuristics collapse:** `FBA` (`1,513` genes) and `RBA` (`1,441` genes) leave more than 2,000 coding genes unmodeled. Unconstrained heuristics strip division, envelope, ribosome quality-control, dominant `OR`-isozyme, and `ndh`-masked Complex I (`nuoA–N`) genes, whereas hard `99/99` KEGG module locks block removal of unused sugar/anaerobic operons (`8.3%` vs. `80.7%` pruned by surviving Phase 2 agents) and push cuts into core housekeeping loci. Daughters divide 2 to 4 times on inherited Generation-0 protein pools before growth uncouples from division (birth-mass shift averaging `3.9x`, up to `26.9x` vs. `0.85x–1.29x`, mean `1.00x`, in surviving Phase 2 agents).
2. **Literature retrieval moderates risk rather than raising per-size survival:** Across an 84-genome size-window panel (`252` candidate lineages, `2,088` candidate divisions; `2,208` total including 6 control lineages), survival at equal deletion counts is comparable across the three agent arms because K-12 gene biology is well covered in local tables and pretraining; external literature surfaced conditional defect warnings that caused agents to stop cutting earlier.
3. **Massive path diversity across viable chassis solutions:** Across the `16` surviving Phase 2 agent finalists (`1,272–2,318` KOs), **`3,443` of `4,290` coding genes (`80.3%`)** were deleted in at least one survivor (`2,413` post-Phase-1), expanding to **`3,630` (`84.6%`)** across all `64` unique study-wide 20-division survivors (`660` universally retained).

---

## Resources

- **Framework:** `https://github.com/McClain-Thiel/yggdrisil` (MIT License; docs at `https://mcclain-thiel.github.io/yggdrisil/`)
- **Application & Data:** `https://github.com/McClain-Thiel/yggdrisil-minimal-ecoli`
- **Manuscript, Data Lineage & Analysis:** [draft.md](draft.md), [data/README.md](data/README.md), [paper_data.py](analysis/paper_data.py), [verify_manuscript.py](analysis/verify_manuscript.py), [statistical_analysis.ipynb](analysis/statistical_analysis.ipynb), [systems_biology.ipynb](analysis/systems_biology.ipynb), [figures.ipynb](analysis/figures.ipynb)
