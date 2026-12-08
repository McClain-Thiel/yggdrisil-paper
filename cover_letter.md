6 December 2026

Editors  
*Cell Systems*  
Cell Press  

Dear Editors,

Please find enclosed our manuscript, **"Agentic deep genome reduction in *Escherichia coli*"**, for consideration as a Research Article in *Cell Systems*.

Recent *Cell Systems* work demonstrated that machine-learning surrogates trained on *Escherichia coli* whole-cell simulations (`EMine-737`, Gherman et al., *Cell Syst.* 16, 101392, 2025) can design reduced genomes reaching roughly 40% deletion of modeled genes, yet existing search heuristics remain blind to functional gene annotations, pathway logic, and experimental essentiality context unless trained on costly whole-cell simulation corpora. Here we show that pairing a language model (`Kimi K3.1 Pro`) with **Yggdrisil**, an open-source persistent state-graph framework, enables deep *E. coli* K-12 MG1655 genome reduction **without running a single whole-cell simulation during search or training**.

Starting from a validated `1,030`-deletion genome derived from `MS56` and holding the *E. coli* whole-cell model (`vEcoli`) strictly out of the search loop for 20-generation three-replicate validation (`>10⁶`-fold dilution of initial Generation-0 protein pools), Yggdrisil agents test at most `100` candidates per run using only RefSeq annotations, Choe et al. Tn-seq calls, KEGG module completeness, and steady-state `FBA`/`RBA` feasibility. Across `30` independent Phase 2 agent runs spanning two cloud inference backends and three literature conditions (`n = 10` per arm), `16/30` agent finalists sustain all 20 divisions in `vEcoli`, removing up to **`2,318` of `4,290` coding genes (`54.0%`)**, up to **`43.7%` of `vEcoli`'s `1,915` modeled genes**, and **`40.2%` of the exact `1,197`-gene subset shared with `EMine-737`** (versus `39.7%` for `EMine-737`).

Three findings make this study particularly suited to *Cell Systems*:

1. **Why simple heuristics fail at scale even when running inside the same state graph:** Given `20`-fold more candidates (`2,000` vs. `100`), unattended Minesweeper and greedy block searches strip unmodeled genes to `3,065–3,511` mean deletions (`40/40` passing static `FBA`/`RBA`, `0/40` surviving `vEcoli`, `p = 5.9 × 10⁻⁸`). Even when stopped prospectively at `≤1,720` deletions and constrained by M9 Tn-seq and `99/99` KEGG module locks, baselines manage only `2/30` (`1/30` unassisted) survivors (`p = 1.5 × 10⁻⁴`). Rigid KEGG preservation blocks deletion of dispensable sugar and anaerobic operons (`8.3%` vs. `80.7%` removed by all `16` surviving Phase 2 agents) and forces heuristics into `FBA`/`RBA`-unmodeled cell-division, envelope, ribosome quality-control, dominant isozyme, and `ndh`-masked Complex I genes, causing Generation-0 protein-dilution arrest after 2 to 4 divisions with oversized cell birth masses averaging 3.9-fold (up to 26.9-fold).
2. **A calibrated negative finding on literature retrieval in model organisms:** Across an `84`-genome (`252`-lineage) size-window cohort, adding a precomputed Edison `PaperQA3` synthesis or live Europe PMC retrieval did not improve survival at matched genome size in well-characterized *E. coli* K-12; instead, surfaced conditional warnings led agents to stop cutting earlier (`1,602.3` vs. `1,823.9` mean deletions).
3. **Combinatorial plasticity of minimal gene sets:** Across all `16` surviving Phase 2 agent finalists (`1,272–2,318` KOs), `3,443` of `4,290` coding genes (`80.3%`) are dispensable in at least one survivor, expanding to `3,630` (`84.6%`) across all `64` study-wide `20`-division survivors, underscoring diverse viable reduction paths enabled by an inspectable state-graph lineage.

This manuscript is original, is not under consideration elsewhere, and has been approved by both authors. The authors declare no competing interests. During manuscript preparation, generative AI assistants were used to help outline, edit, and format text as disclosed in the Declarations section, while the experimental methodology uses language-model agents as explicitly documented in STAR Methods. All framework and application code, frozen prompts, statistical verification scripts, and supplemental tables are prepared for open MIT-licensed release (`https://github.com/McClain-Thiel/yggdrisil` and `https://github.com/McClain-Thiel/yggdrisil-minimal-ecoli`).

Suitable reviewers with complementary expertise in whole-cell modeling, minimal genomes, and AI-guided biological design include:

- **Lucia Marucci** (University of Bristol): whole-cell *E. coli* modeling and `EMine-737` / Minesweeper genome reduction.
- **Markus W. Covert** (Stanford University): *E. coli* whole-cell modeling (`vEcoli`).
- **Byung-Kwan Cho** (KAIST): *E. coli* reduced-genome engineering (`MS56`) and genome-wide Tn-seq essentiality.
- **Bernhard O. Palsson** (UC San Diego): *i*ML1515 genome-scale metabolic modeling and minimal *E. coli* strains.
- **Jure Leskovec** (Stanford University): AI agents for genetic perturbation and biomedical research (`BioDiscoveryAgent`, `Biomni`).
- **James Zou** (Stanford University): multi-agent biological design systems (`Virtual Lab`).

Thank you for considering our work.

Sincerely,

**McClain Thiel** (`ucbt042@ucl.ac.uk`)  
**Chris P. Barnes** (Lead Contact, `christopher.barnes@ucl.ac.uk`)  
Department of Cell and Developmental Biology  
University College London, London, UK
