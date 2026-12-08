# Agentic deep genome reduction in *Escherichia coli* (Computational Methods & Study Summary)

**McClain Thiel and Chris P. Barnes**  
Department of Cell and Developmental Biology, University College London · Updated 6 December 2026

> This concise technical summary supersedes the 3 November 2026 study proposal and reflects the completed `n = 10` Phase 2 benchmark, `84`-genome size-window panel, and whole-cell mechanistic autopsy reported in [draft.md](draft.md).

## Question and Framing

Does combining language-model agents with a persistent state graph and bioinformatics tools outperform fixed combinatorial search heuristics at deep *E. coli* genome reduction when held-out whole-cell simulations are excluded from search? Furthermore, in a maximally studied organism like *E. coli* K-12 MG1655, does adding a static precomputed literature synthesis or live Europe PMC retrieval improve per-size viability beyond local annotations and metabolic checks?

## Architecture and Protocol Separation

1. **Canonical state-DAG (`Yggdrisil v0.1.0`):** Each state is the canonical set of deleted protein-coding `b`-numbers out of `4,290` `NC_000913.3` loci. Actions delete `1 to 100` retained genes. Equivalent deletion sets merge into shared nodes; failed states stay visible with cached evaluations so the **Navigator** can backtrack and direct the **Explorer**.
2. **In-loop signals (fast, incomplete):** Every candidate computes genome size, `iML1515` `FBA` (`1,513` genes, `COBRApy v0.32.1`), `RBA` (`1,441` genes, `0.10 h⁻¹` floor calibrated on `MDS42`/`MS56`), Choe et al. LB/M9 Tn-seq calls, and `112` KEGG pathway module completeness checks. Only `FBA > 0` and feasible `RBA` states can expand.
3. **Held-out whole-cell evaluation (`vEcoli`):** Strictly zero `vEcoli` calls occur during search or training. Each frozen finalist (plus the 84-genome size-window cohort) is simulated in aerobic unsupplemented M9 glucose (`37 °C`, `operons=False`, `single_daughters=True`, seeds `101, 211, 307`) for up to `20` divisions (`10,800 s` simulated cell limit).

## Summary of Main Results

- **Agents (`n = 10` per arm, `≤100` candidates/run across OpenRouter [routed to DeepInfra `bf16`] and Amazon Bedrock):** `16/30` (`53.3%`, Wilson 95% CI `36.1%–69.8%`) completed all 20 divisions across all three `vEcoli` seeds with `0` LP solver recovery events (`14.1` divs and `1,823.9` KOs with no literature; `12.4` divs and `1,778.6` KOs with a precomputed Edison report; `14.8` divs and `1,602.3` KOs with live Europe PMC search). Provider batches showed no difference (`p = 0.51`). Deepest survivors reached `2,318` (`54.0%`), `2,144` (`50.0%`), `1,933` (`45.1%`), and `1,898` (`44.2%`; `836/1,915 = 43.7%` `vEcoli` modeled genes; `481/1,197 = 40.2%` vs. `39.7%` for `EMine-737`).
- **2,000-candidate baselines (`20x` search budget):** Unattended Minesweeper and greedy runs (`n = 40`) passed `FBA`/`RBA` in `40/40` runs (`3,065.2–3,511.2` mean KOs) yet went `0/40` (`0.03–4.5` divs) in `vEcoli` (`p = 5.9 × 10⁻⁸`). Stopped prospectively at `≤1,720` KOs (`n = 30`), baselines went `2/30` (`1/30` unassisted; `0.5–6.3` divs, `p = 1.5 × 10⁻⁴`).
- **Literature ablation & mechanism:** Across `84` unique frozen size-matched genomes (`252` candidate lineages, `2,088` candidate divisions; `2,208` total including 6 control lineages), survival at fixed deletion size did not differ across literature arms; live warnings instead curbed search depth. Mechanistic profiling across all `16` surviving Phase 2 agents vs. `18` failing stopped baselines showed agents pruned conditional catabolic operons (`80.7%` vs. `8.3%`) while sparing `FBA`/`RBA`-unmodeled division/envelope/QC loci, dominant isozymes, and Complex I (`1.1` vs. `6.4–12.4` `nuo` deletions), preventing Gen `2–4` inherited-protein dilution arrest (`3.9x` mean, `26.9x` max birth-mass shift vs. `1.00x` in surviving agents).

## Limitations Kept Explicit

All validations are *in silico* expression knockouts (`operons=False`) in aerobic M9 glucose rather than wet-lab DNA excisions; `2,375` K-12 coding genes sit outside `vEcoli`'s active 5-process panel; all Phase 2 runs use a single non-refusing model (`Kimi K3.1 Pro`) starting from a `1,030`-KO `MS56`-derived root.
