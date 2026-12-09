<!--
Local working draft for the Yggdrisil genome-reduction paper (*Cell Systems* Research Article format).
Includes Main Manuscript, inline Figures 1-6, and Supplemental Information (Notes S1-S3 and Tables S1-S4) in one file for review.
Add inline notes anywhere as [NOTE: your note] or HTML comments (no dollar signs).
Status:
  - Front matter (Title, Highlights, In brief, Summary), Introduction, Results Subsections 1-5 + Table 1, Discussion, Limitations of the study, Resource availability, Declarations, Figures 1-6 (inline + legends), STAR Methods, References 1-32, and Supplemental Information (Notes S1-S3, Tables S1-S4): complete and verified against the N = 30 repaired dataset
-->

# Agentic deep genome reduction in *Escherichia coli*

McClain Thiel¹,* and Chris P. Barnes¹,²,*  
¹Department of Cell and Developmental Biology, University College London, London, UK  
²Lead contact  
*Correspondence: ucbt042@ucl.ac.uk (M.T.), christopher.barnes@ucl.ac.uk (C.P.B.)

## Highlights

- Yggdrisil is an agentic framework that pairs AI agents with persistent state graphs
- Yggdrisil found minimized E. coli genomes that cut up to 54.0% of coding genes
- Agents average 12.4 to 14.8 whole-cell divisions vs. 0.03 to 6.3 for baselines
- Agents outperform greedy and Minesweeper baselines uncapped and at equal size

## In brief

Thiel and Barnes introduce Yggdrisil, a persistent state-graph framework in which AI agents use bioinformatics tools and metabolic models to reduce the *Escherichia coli* genome, removing up to 54.0% of coding genes while remaining stable in in silico whole-cell validations and outperforming established baselines.

*[Graphical abstract placeholder]*

## Summary

Designing deeply reduced bacterial genomes that remain viable, reproducing, and stable across generations is a central challenge in synthetic biology. Complex gene network interactions make large deletion combinations hard to predict across a massive combinatorial space with incomplete knowledge of gene function, while evaluating candidates, even in silico, is slow and expensive. We introduce Yggdrisil, an agentic framework that proposes *Escherichia coli* gene deletions using local bioinformatics tools and metabolic models before evaluating final designs in a whole-cell model (vEcoli). Across three configurations (10 runs of up to 100 candidates each: no literature, a precomputed Edison report, and live literature search), agents averaged 14.1, 12.4, and 14.8 divisions in vEcoli, versus 0.03 to 4.5 uncapped and 0.5 to 6.3 at matched size for 2,000-candidate greedy and Minesweeper baselines. Sixteen of 30 agent runs completed all 20 divisions, removing up to 2,318 coding genes (54.0%).

## Introduction

Reducing the number of genes in a bacterial genome as far as possible while keeping the cell viable is a core task of engineering biology, and it is useful both as a test and as a tool. As a test, a cell that survives the loss of large parts of its genome shows that we understand gene function and gene networks well enough to predict what is dispensable. The 473-gene JCVI-syn3.0 is the best-known example, and the large share of its genes with unknown function shows how much is still left to learn [1]. As a tool, a minimized genome strips out confounding functions and unneeded pathways, which makes a simpler and more predictable chassis and can improve performance on specific tasks [2].

*E. coli* is a common target for this work because it is ubiquitous in wet-lab biology and well characterized. Strains such as MDS42, with about 14% of the K-12 genome removed [2], and MS56, with about 23% removed [3], were built by painstakingly deleting regions carefully chosen by experts, one round of removals at a time. More recently, computational approaches have been used to design reduced genomes that stay viable in silico. Minesweeper and the Guess/Add/Mate Algorithm (GAMA) are two such hand-designed algorithms. Minesweeper is a staged divide-and-conquer search, and GAMA is a biased genetic algorithm. Both propose sets of gene knockouts, run a whole-cell model simulation, and check whether the simulated cell still divides [4]. Both were developed on the *Mycoplasma genitalium* whole-cell model [4], and Minesweeper was later adapted to *E. coli*, where an ML-based proxy model of the whole-cell simulations cut computational time by about 95% and helped reach the in silico `EMine-737` genome with roughly 40% of the modeled genes removed [5]. A variational autoencoder has also been proposed as a generative version of this approach, reaching roughly 40% size reductions in the *E. coli* whole-cell model [6]. However, these methods are primarily heuristic or statistical approaches, leaving substantial room to incorporate biological reasoning, functional annotations, and the scientific literature directly into the design process.

Ideally, we would like to bring biological background knowledge and reasoning into a system that iteratively deletes genes and tracks cell lineages, similar to how genome reduction is carried out experimentally. This lends itself well to tree- and graph-based state search, one of the oldest classes of algorithms in artificial intelligence [7]. State search involves defining a state of the world and the transitions that lead from one state to the next, then exploring states repeatedly until finding a viable solution or an optimum, as in breadth-first, depth-first, and heuristic A* search [7, 8]. More recently, large language model (LLM) agents have been combined with state search such that agents take on roles traditionally handled by deterministic algorithms, such as proposing actions and deciding which nodes to expand. In Tree of Thoughts and Language Agent Tree Search (LATS), a language model proposes and scores candidate steps inside a conventional tree search [9, 10]. Other systems allow agents to drive node expansion directly, such as The AI Scientist-v2, where an experiment-manager agent runs a best-first search and decides which nodes to expand [11].

These agentic search methods were primarily designed for verifiable domains such as mathematical reasoning, web navigation, and code generation, which are characterized by concrete, fast, and relatively noiseless rewards [10]. Biological design tasks present a different set of challenges. Wet-lab experiments are slow, costly, and noisy, which remains a major barrier to closed-loop experimental design [12]. Computational surrogates trade biological fidelity for speed and therefore rarely capture the accurate dynamics of a living cell [13]. Even when agents are applied to single-gene or few-gene perturbation design [14], deep genome reduction adds severe combinatorial path dependence: because redundant pathways and gene interactions link distant loci, early deletions constrain which remaining genes can still be removed later without killing the cell.

Here we introduce Yggdrisil, an open-source framework that uses LLM-powered agents with a persistent state graph for deep *E. coli* genome reduction. Rather than following a fixed heuristic, a coordinator agent navigates a branching tree structure of candidate genomes while an explorer agent inspects common bioinformatics tools and metabolic models to propose targeted gene deletions. Every tested state remains recorded and accessible, allowing agents to backtrack or explore alternative paths. We use the Vivarium port of whole-cell *E. coli* (vEcoli) to validate the stability of our proposed genomes, running the simulation for up to 20 generations, and benchmark three agent configurations against greedy and Minesweeper baselines. Across these benchmarks, agent-guided search substantially outperforms both baselines and produces stable genomes reduced by up to 54.0% of *E. coli* coding genes and up to 43.7% of modeled whole-cell genes, matching or exceeding prior whole-cell reduced-genome designs without running whole-cell simulations during search.

## Results

### Overview of Yggdrisil and the genome-reduction setup

In Yggdrisil, a search runs on a persistent directed acyclic graph consisting of three primitives: states, transitions between states (edges), and a search policy such as an agent (Figure 1A). For *E. coli* genome reduction, each state is a binary presence-absence array across the 4,290 protein-coding genes of *E. coli* K-12 MG1655 [15], and each node transition deletes 1 to 100 of the remaining genes. Node identity depends only on which genes are present or deleted; therefore, identical genomes reached in different orders merge onto the same node, and failed candidates remain in the graph as negative feedback. Yggdrisil uses a two-agent design built on Google's Agent Development Kit (ADK) [16], where one agent is responsible for trajectory planning and the other is responsible for local genome design. At each step, the Navigator Agent chooses which branch of the graph to expand next, reviewing tested states and notes from earlier steps and backtracking to an earlier ancestor when a branch fails or stalls. Given that selected parent state, the Explorer Agent proposes the next node transition by choosing which remaining genes to remove, and Yggdrisil applies those deletions to create new child states in the graph.

During search, the agents rely on fast local bioinformatics tools and metabolic models to estimate whether a candidate genome is viable, while we reserve longer-running *E. coli* whole-cell simulations for more robust post-search validation (Figure 1B). Evaluating a single candidate lineage for 20 generations in `vEcoli` [17] can take several hours and is prohibitively slow to run inside a search loop. To guide its proposals, the Explorer Agent has access to local tools covering gene identifiers and RefSeq functional descriptions [15], single-gene transposon-sequencing (Tn-seq) essentiality calls in LB and M9 media [18], `iML1515` metabolic network membership and gene-reaction rules [19], Kyoto Encyclopedia of Genes and Genomes (KEGG) orthology groups and 112 pathway modules (including whether proposed deletions break a module) [20, 21], and cumulative deletion counts and differences between states. Whenever a new candidate genome is committed to the graph, Yggdrisil automatically computes and adds five attributes to the state of that node: deleted and remaining coding gene counts, steady-state growth rate in flux balance analysis (FBA) on `iML1515` via `COBRApy` (1,513 mapped genes) [19, 22], proteome and ribosome feasibility in resource balance analysis (RBA) via `RBApy` and `RBAtools` at a `0.10 h⁻¹` growth floor (1,441 mapped genes) [2, 3, 23], deleted-gene counts by Tn-seq essentiality class [18], and intact KEGG pathway module count [20, 21].

Only states with positive `FBA` growth and feasible `RBA` allocation can be expanded further, preventing searches from building additional deletions onto infeasible states. A search terminates either when an agent decides a state should be terminal by proposing no transitions to new states, or when the system hits a budget limit (number of candidate genomes, steps, active wall time, or token and inference usage; Notes S1 and S2). Once a search terminates, we take its deepest candidate genome passing both `FBA` and `RBA` and evaluate it separately in our default `vEcoli` setup (unsupplemented aerobic M9 minimal glucose across three replicate seeds for up to 20 generations).

We split the experiments into two phases so that our main comparisons focused on high-risk deletions rather than easy, low-risk ones (Figure 1B). In Phase 1, we ran a single search configuration from an existing reduced strain to clear out safe deletions and find a deeper candidate genome that remained stable right up to the point where further cuts begin to risk division failure. Specifically, we started from `MS56` [3], a wet-lab reduced `MG1655` derivative with 20.8% of protein-coding genes removed (893 of 4,290 genes). We chose `MS56` because it was stable in our default `vEcoli` evaluation, unlike deeper reduced strains such as `D41c` [24], which arrested after a single division. Running the Yggdrisil agent with only these local bioinformatics tools from `MS56` gave a 97.3% pass rate across three 50-candidate runs (146 of 150 candidates passing `FBA` and `RBA`), and the deepest trajectory removed 137 additional genes to reach 1,030 total deletions (24.0% of coding genes, with 99 of 112 KEGG modules intact). This 1,030-deletion genome reached 20 generations across three separate trials, matching wild-type `MG1655` and establishing a stable starting point for Phase 2 exploration, where deletions carry a much higher risk of failure.

### Deep genome reductions with Yggdrisil agents

In Phase 2, we compared three Yggdrisil agent configurations, all using `Kimi K3.1 Pro` for the Navigator and the Explorer (Figure 2A; Table 1). In the **no literature** configuration, the agent was given only local bioinformatics tools designed to provide fast feedback during search, with no literature report or external search. In the **precomputed literature** configuration, we prompted the Edison Scientific literature search agent (PaperQA3; Note S3) once before the runs to generate a background report bringing the agent up to date on minimal and reduced *E. coli* genomes, and placed that report in the Navigator's prompt and shared memory. The report summarized published *E. coli* K-12 genome-reduction studies, dispensable chromosomal regions and condition-specific pathways in aerobic M9 glucose, and known synthetic-lethal gene dependencies. In the **live literature** configuration, the agent received the local bioinformatics tools, the precomputed Edison report, and a dedicated research subagent able to query and read full-text papers from Europe PMC during the run.

Removing large numbers of genes is only useful if the resulting cell survives and continues to reproduce, creating a trade-off between deletion depth and multi-generation stability in `vEcoli` evaluation (Figure 2B; Table 1). Running `vEcoli` for 20 generations tests long-term genome stability by checking whether a cell can synthesize the molecules it needs to keep dividing, rather than coasting for a few divisions on carryover proteins present in the initial wild-type cell state (which are diluted more than a million-fold across 20 binary divisions) [5, 17]. Tracking completed divisions also separates highly stable genomes that reach all 20 generations from genomes that divide for several generations before dying out and genomes that fail within the first one or two divisions.

We ran 10 independent Yggdrisil searches for each agent configuration, totaling 30 finalists (Figure 2; Table 1; Table S1). Of these 30 finalists, 16 completed all 20 divisions across all three `vEcoli` replicates (53.3%; Wilson 95% confidence interval, 36.1% to 69.8%). Agents with no literature cut deepest on average (1,823.9 mean deletions, with 6 of 10 runs completing 20 divisions), producing two surviving genomes with roughly half or more of all K-12 coding genes removed (54.0% and 50.0%; Figure 2B). Agents given precomputed literature reached a similar average depth (1,778.6 mean deletions, 4 of 10 completing 20 divisions), whereas agents with live literature stopped at shallower cuts on average (1,602.3 mean deletions, 6 of 10 completing 20 divisions). Overall division counts and 20-division survival did not differ significantly across the three configurations (Figure 2; Table 1; Table S1).

The deepest 20-division agent designs surpass both wet-lab reduced *E. coli* strains and prior state-of-the-art computational designs while using zero whole-cell simulations during search or training [5, 6]. Across all 4,290 K-12 coding genes, our deepest survivors removed 54.0%, 50.0%, 45.1%, and 44.2% of coding genes, exceeding minimal-medium laboratory strains such as `MS56` at 20.8% [3] and `DGF-298` at roughly 35.6% of chromosome length [25], as well as pangenome variational autoencoder designs at roughly 40% [6]. Within the 1,915 coding genes actively modeled in `vEcoli`, these survivors removed up to 43.7% of modeled functional genes, and on the exact 1,197-gene subset shared with the prior whole-cell state of the art `EMine-737`, our 1,898-deletion live-literature design removed 40.2% versus 39.7% for `EMine-737` [5].

### Benchmarking against existing methods

We benchmarked LLM-powered Yggdrisil search against the same search framework powered by two non-agent baseline approaches: naive block deletion and Minesweeper [4, 5]. We define block deletion as removing a pseudo-random selection of between 1 and 100 remaining genes in a single step. We use multi-gene blocks because single-gene deletion across a 4,290-gene search space is prohibitively slow compared with the up to 100 genes per node that Yggdrisil agents can delete. Block baselines start with 100-gene blocks and anneal through smaller sizes (50, 25, 10, 5, and 1 gene) whenever the previous block fails `FBA` or `RBA`. We either test one block per step in random block search or test up to eight blocks and promote the deepest passing state in greedy block search. We also implemented Minesweeper, which runs a staged divide-and-conquer search that similarly tests large gene segments first, recursively splits failing segments into smaller subsegments, and combines viable cuts [4, 5].

Across these baselines, we progressively added compute, biological filters, and deletion caps to test whether strengthened heuristics could match agent performance. Because every baseline proposal is gated by passing `FBA` and `RBA` before a node can be expanded, unguided searches rarely expand large deletion blocks. In practice, both search families tend to fall back to small gene reductions of 10, 5, or 1 gene; if any of those reductions pass the `FBA` and `RBA` gates, that node is expanded and the process repeats. On the same 100-candidate budget used by the agents, blind block and Minesweeper searches therefore made little headway, adding only 10 to 100 deletions beyond the starting genome (Table S2). To give the non-agent baselines a fairer comparison on total compute, we increased their budget 20-fold to 2,000 candidate genomes.

Even with 2,000 candidates, non-agent baselines failed when left to run with no cap on total deletions. Alongside blind Minesweeper, we tested stronger versions of greedy block search and Minesweeper that manually protected M9-essential genes [18] or preserved all starting KEGG pathways. Across 40 uncapped 2,000-candidate runs, these four baselines averaged roughly 3,300 gene deletions (3,065 to 3,511 per method) while still passing `FBA` and `RBA`, yet none of the 40 runs reached the 20-division survival benchmark in `vEcoli`, averaging only 0.03 to 4.5 divisions (Figure 3A; Table 1; Table S2). One might expect `FBA`- and `RBA`-passing proposals to succeed in `vEcoli` as well, since the simulations share core metabolic structure, but `FBA` and `RBA` model far fewer genes in total than `vEcoli`. Unlike fixed heuristics, which keep deleting unmodeled genes whenever steady-state checks pass, LLM-based agents can incorporate broader gene annotations to navigate this incomplete model coverage.

A major advantage of LLM-based agents is that they can choose to stop when they no longer see viable paths to additional deletions. To make the baselines stronger still, we normalized total deletion depth by capping the 2,000-candidate baseline trajectories at 1,720 total deletions, matching the mean deletion depth of the initial agent runs (Figure 3B; Table 1). Even at matched deletion depth, blind random block search, blind greedy block search, and blind Minesweeper failed to complete 20 divisions in any run (0 of 15), averaging just 1.0, 1.5, and 2.9 divisions in `vEcoli`. Adding manual M9-essentiality and KEGG-pathway filters on top of this 1,720-deletion cap improved stability only modestly: across the 15 filtered runs, mean divisions ranged from 0.5 to 6.3 and only 2 of 15 runs completed 20 divisions (1 of 5 in M9-filtered Minesweeper and 1 of 5 in pathway-filtered greedy search; Figure 3B; Table 1). Even when given 20 times more candidate evaluations, hand-crafted biological filters, and an external stopping cap matched to agent deletion depth, the baselines still fell far short of Yggdrisil agents (2 of 30 stopped baseline runs versus 16 of 30 agent runs completing 20 divisions, Fisher's exact p = 1.5 × 10⁻⁴; Table 1). Together, these results suggest that LLM-based agents can reason effectively over multi-step genome construction from partial local signals where fixed heuristics and manual filters cannot.

**Table 1. Phase 2 genome-reduction benchmark across Yggdrisil agents and baselines**

| Method | Max search nodes | Runs (*n*) | Deleted coding genes, mean (range) | Mean divisions in `vEcoli` | Runs completing 20 divisions |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Controls (Phase 1 endpoints)** | | | | | |
| Wild-type MG1655 | N/A | 1 control | 0 | 20.0 | 1/1 (all batches) |
| Phase 1 starting genome (MS56 + 137 agent deletions) | N/A | 1 control | 1,030 | 20.0 | 1/1 (all batches) |
| **Phase 2 Yggdrisil agents** | | | | | |
| Agent (no literature) | 100 | 10 | 1,823.9 (1,445 to 2,318) | 14.1 | 6/10 (60%) |
| Agent (precomputed literature) | 100 | 10 | 1,778.6 (1,272 to 2,140) | 12.4 | 4/10 (40%) |
| Agent (live literature) | 100ᵃ | 10 | 1,602.3 (1,375 to 1,898) | 14.8 | 6/10 (60%) |
| **Phase 2 baselines (stopped at ≤ 1,720 deletions)** | | | | | |
| Random block (blind) | 2,000 | 5 | 1,711.0 (1,705 to 1,715) | 1.0 | 0/5 (0%) |
| Greedy block (blind) | 2,000 | 5 | 1,652.0 (1,405 to 1,720) | 1.5 | 0/5 (0%) |
| Minesweeper (blind) | 2,000 | 5 | 1,705.6 (1,700 to 1,711) | 2.9 | 0/5 (0%) |
| Minesweeper (M9-filtered) | 2,000 | 5 | 1,695.4 (1,680 to 1,718) | 6.3 | 1/5 (20%) |
| Greedy block (M9-filtered) | 2,000 | 5 | 1,685.0 (1,680 to 1,705) | 0.5 | 0/5 (0%) |
| Greedy block (pathway-filtered) | 2,000 | 5 | 1,714.0 (1,710 to 1,715) | 6.1 | 1/5ᵇ (20%) |
| **Phase 2 baselines (unattended, no deletion ceiling)** | | | | | |
| Minesweeper (blind) | 2,000 | 10 | 3,065.2 (2,538 to 3,239) | 0.7 | 0/10 (0%) |
| Minesweeper (M9-filtered) | 2,000 | 10 | 3,511.2 (3,465 to 3,558) | 0.1 | 0/10 (0%) |
| Greedy block (M9-filtered) | 2,000 | 10 | 3,391.0 (3,095 to 3,495) | 0.03 | 0/10 (0%) |
| Greedy block (pathway-filtered) | 2,000 | 10 | 3,323.3 (3,273 to 3,378) | 4.5 | 0/10 (0%) |

*All Phase 2 runs start from the shared 1,030-deletion Phase 1 genome. "Max search nodes" is the maximum number of candidate genome nodes generated during search and checked with local FBA and RBA. Whole-cell `vEcoli` simulations are run on finalist genomes across three replicate seeds for up to 20 cell divisions. ᵃAssigned limit of 100 search nodes per run (mean 82.7 realized in live literature; Table S1). ᵇIncludes one lineage with linear-program solver recovery (STAR Methods).*

### Comparing literature search strategies

To test how runtime literature availability affects agent genome design, we compared three Phase 2 configurations: **no literature** (local bioinformatics tools only), **precomputed literature** (the static Edison literature report loaded at start), and **live literature** (both the report and live Europe PMC search during the run). Across the primary Phase 2 runs, all three configurations achieved similar 20-division survival rates in `vEcoli`, but live literature runs terminated search at shallower reductions on average than precomputed literature or no literature runs (Table 1; Figure 2).

Adding external literature also consumed substantially more compute and inference budget per run, while nudging live-literature agents toward smaller, more cautious proposals. In the live literature configuration, runs recorded 40 to 76 Europe PMC searches or cached responses per inspected trace and averaged 82.7 realized search nodes before hitting shared token-spend limits, compared with 100.0 nodes across all 10 no-literature and all 10 precomputed-literature runs (Table 1; Table S1). Live literature agents also averaged slightly fewer net deletions per search node (7.0 vs. 7.5 and 7.9), consistent with more cautious target selection. When Europe PMC searches failed to return supplementary K-12 deletion tables or surfaced stress-phenotype caveats, search traces recorded explicit caution before proposing cuts--for example, seed 461 noted: *"No exact additional deletion regions, synthetic lethalities, or M9-specific growth defects were verified from accessible primary text in this pass; annotation-only candidate lists would be inference and are intentionally not promoted as experimentally deleted sets."*

Because live literature runs terminated search earlier, finalist comparisons alone cannot separate whether literature access improved genome stability at a given deletion depth or simply curbed how deeply the agents cut. To compare designs at matched genome sizes, we sampled intermediate and finalist genomes from the five initial search seeds across five methods (the three agent configurations plus the two block baselines) and five deletion-size windows (from 1,200 to more than 2,150 deleted genes); of the 125 possible seed-by-method-by-window cells, 87 were reached by the search trajectories, yielding 84 unique genotypes after deduplicating 3 shared shallow block-baseline genomes (Figure 4; Table S3). Across all three shared windows up to 1,799 deletions, the three agent configurations showed similar division counts and 20-division survival rates (Figure 4; Table S3). Past roughly 1,800 deletions, `vEcoli` stability declined even for agent designs, with only no-literature and precomputed-literature trajectories entering the deepest windows and the 2,318-deletion no-literature design remaining the sole survivor above 2,150 deletions, whereas the blind block baselines failed almost immediately beyond 1,299 deletions (Figure 4; Table S3).

Together, these results show that for a heavily studied organism like *E. coli* K-12 MG1655, external literature retrieval did not improve viability at a fixed deletion depth because local RefSeq, KEGG, and Tn-seq tables alongside pretrained model knowledge already cover core K-12 biology. Instead, surfacing unverified edge cases and spending tokens on live retrieval made the agents more conservative and reduced how deeply they cut. We expect live literature synthesis to offer greater value in poorly annotated non-model organisms, where local pathway and essentiality databases are much sparser.

### Systems biology of the reduced genomes

To understand what the agents learned about *E. coli* biology and why their surviving designs held up across 20 generations, we audited gene-deletion diversity, model-compartment targeting, pathway specialization, and multi-generation growth trajectories across the finalists (Figures 5 and 6; Table S4). First, viable deep reductions did not converge on a single minimal gene set: agents used widely different combinations of deletions across runs. Across the 16 surviving Phase 2 agents alone, 80.3% of all K-12 coding genes (3,443 of 4,290) were deleted in at least one survivor, expanding to 84.6% (3,630 genes, leaving 660 universally retained) across all 64 study-wide 20-division survivors (Figure 5A). Comparing our two deepest functional reductions shows how distinct search paths reach a similar modeled-gene floor in `vEcoli` (Figure 5B): the live-literature 1,898-deletion survivor and the no-literature 2,318-deletion survivor deleted almost the same number of active `vEcoli` genes (836 vs. 827 of 1,915), with the no-literature design reaching deeper overall by removing 429 additional unmodeled genes (1,491 vs. 1,062).

Crucially, agents did not achieve high survival by "reward-hacking" gaps between the search models (`iML1515` FBA/RBA) and the held-out `vEcoli` evaluation. Search tools never exposed which genes belonged to `vEcoli`'s 1,915-gene panel, so agents had no way to single out `vEcoli`-unmodeled loci deliberately. Auditing all 3,260 post-Phase-1 genes confirms that the 16 surviving agents deleted a slightly smaller share of genes unmodeled in both models (20.1% of 1,591 genes) than of FBA-modeled `iML1515` genes (23.0% of 1,229 genes), and trimmed fewer FBA-blind `vEcoli`-only genes (14.7% of 440 genes) than stopped baselines (17.6%; Figure 6B).

Instead, agents recognized that wild-type MG1655 carries large suites of genes specialized for environments and stressors absent in standard aerobic M9 glucose, and systematically stripped those condition-specific operons (Figure 6A; Table S4). Across remaining post-Phase-1 genes, the 16 surviving agents removed an average of 64.3% of non-glucose sugar uptake and catabolic operons (75 genes spanning xylose, maltose, ribose, fucose, galactose, arabinose, and sugar alcohols), 68.0% of anaerobic respiration and hydrogenase systems (55 genes including `nar`, `nap`, `nir`, `nrf`, `dms`, `frd`, and `hy*`), 68.1% of fimbrial, curli, and biofilm-matrix clusters (28 genes), and 46.9% of restriction-modification and CRISPR-Cas defenses (8 genes), roughly two to four times more than size-stopped baselines (Figure 6A). On the curated `Table S4` catabolic panel, agents removed 80.7%, whereas rigid pathway-filtered baselines--forced to preserve all 99 starting KEGG modules--could remove only 16.7% (8.3% across all 18 failing informed baselines). Blocked from pruning KEGG-mapped sugar modules, failing baselines diverted cuts into unmodeled core cell-division, envelope, quality-control, and isozyme genes (Figure 6A; Table S4) as well as respiratory Complex I (`nuoA` to `nuoN`, masked in `iML1515` by `ndh`), deleting 6.4 and 12.4 Complex I subunits on average in M9-filtered and blind Minesweeper versus 1.1 in surviving agents.

Beyond pruning condition-specific pathways, agent traces show biological constraints that were invisible to both steady-state FBA/RBA and whole-cell `vEcoli` simulation, alongside pathway "pivot points" described in prior minimal-genome work [4] (Figure 6C). Across the eight intact protein-coding toxin-antitoxin (TA) gene pairs remaining at Phase 2 start (none modeled in `iML1515`, and seven of eight unmodeled in `vEcoli`), agents explicitly coupled cognate partners so an active toxin would not be left unopposed in vivo. For instance, the seed 103 Navigator instructed: *"never delete an antitoxin while retaining its cognate active toxin; include a TA module only if both partners are present and clean"*, and its Explorer deleted five complete TA modules together (*"Both partners of every included TA pair are deleted together"*) while excluding incomplete or Tn-seq-flagged remnants (*"yefM/b2017 was essential and yoeB was therefore not paired; mazF, relBE, mqsR, rnlAB, and hicB were already deleted, preventing clean complete-pair additions, and singleton antitoxins were not deleted"*). Whenever surviving agents touched one of these eight TA pairs (66 events), they deleted both genes together 83.3% of the time (55 of 66) and left an orphan antitoxin just 6.1% (4 of 66), whereas stopped baselines deleted complete pairs only 31.3% of the time (26 of 83) and left potentially toxic orphan antitoxins in 30.1% of events (25 of 83; Fisher's exact p = 1.3 × 10⁻¹⁰; Figure 6C). At redundant metabolic pivot points [4], individual surviving agents also took opposite branches without ever disrupting both (0 of 16), such as disrupting respiratory Complex I (`nuoA` to `nuoN` in 4 survivors, including one deleting all 13 subunits) versus `ndh` (1 survivor), or deleting pentose-phosphate transketolase `tktA` (1 survivor) versus `tktB` (5 survivors).

Finally, whole-cell birth-mass trajectories explain why failing heuristic baselines passed static metabolic checks yet still collapsed several generations later (Figure 6D). Every `vEcoli` lineage begins Generation 0 with wild-type protein pools, letting cells missing essential division or envelope genes coast through 2 to 4 divisions before those initial proteins dilute out. In failing pathway-filtered greedy runs stopped at 1,720 deletions, birth mass ballooned to a mean of 3.9-fold (and up to 26.9-fold) its initial size as growth uncoupled from division before collapse, whereas all 48 lineages from the 16 surviving Phase 2 agents maintained stable 1.00-fold birth mass through all 20 generations (Figure 6D).

## Discussion

We believe that LLMs, when structured by carefully designed harnesses and running inside purpose-built frameworks, can be very effective at biological design [12, 26, 27, 28]. Here we show that `Kimi K3.1 Pro` running inside the Yggdrisil framework designs deeply reduced *E. coli* genomes faster and more efficiently on a per-sample basis than handcrafted search algorithms and other algorithmic approaches [4, 5, 6]. Across our benchmarks, Yggdrisil produced stable genomes reduced by up to 54.0% of *E. coli* coding genes (and reduced by 43.7% across genes modeled by whole-cell *E. coli* in silico), matching or surpassing prior machine-learning and whole-cell designs [5, 6] where 2,000-candidate greedy and Minesweeper baselines repeatedly failed.

Deep genome reduction benefits from a branching state graph because gene interactions can turn individually benign deletions into lethal combinations several steps later. At each node in its directed acyclic graph, Yggdrisil records the candidate's binary gene-deletion state alongside its `FBA` growth rate, `RBA` proteome feasibility, Tn-seq essentiality counts, and intact KEGG module count, and exposes that full graph of passing and failing states to the agent. In our Phase 2 runs, when proposed cuts failed `FBA` or `RBA` checks, the Navigator used these recorded branches to steer around dead ends, backtrack to earlier viable ancestors, and continue along other paths rather than stalling on a single greedy trajectory. Keeping explicit lineages could also help in the wet lab: if a deeply reduced leaf strain fails to grow in vivo, researchers can step back up the tree to viable intermediate ancestors along the same path. Agent-generated designs also did not converge onto a single reduction path across our stable runs. Across our 16 surviving Phase 2 agent finalists alone, 3,443 of the 4,290 K-12 coding genes (80.3%) were deleted in at least one survivor, expanding to 3,630 genes (84.6%) across all 64 study-wide survivors.

Recent work has shown that LLMs can power agents that design nanobodies, plan CRISPR experiments, and prioritize genetic perturbations, and even design protein binders and antibody regions directly through reasoning and code [14, 26, 27, 28, 29]. Compared with deterministic heuristics, an LLM is capped by its context window rather than scanning arbitrarily large tables, yet it is far more flexible and can bring together much more diverse information, from unstructured gene descriptions and pathway logic to essentiality screens and papers. Compared with human researchers, agents can search literature and cross-reference annotations orders of magnitude faster while holding hundreds of candidate genes in context at once. Two other capabilities matter here. First, LLMs and agents can form a hypothesis and look a few steps ahead through planning, recognizing that knocking out one gene now could create a synthetic-lethal combination with another knockout later. Second, they can work past noise in messy biological data and incomplete models instead of treating every warning flag as a hard rule.

Traditional search methods such as Minesweeper and greedy block search illustrate this gap. Even when run inside the same Yggdrisil framework, they fail to match the performance of an LLM because they rely on strict cutoff gates and cannot reason through incomplete or noisy signals. Steady-state `FBA` and `RBA` model only about a third of *E. coli* coding genes (35.3% and 33.6%), leaving out hundreds of cell-division, envelope, and ribosome quality-control genes included in the 1,915-gene whole-cell model. Passing `FBA` and `RBA` is therefore a noisy, partial signal: while not wrong about steady-state metabolism, it is not the whole story. Unconstrained greedy and Minesweeper runs treat static feasibility as enough and strip essential division, envelope, quality-control, and Complex I genes that cause cells to fail two to four divisions later once inherited Generation-0 proteins dilute out. Adding strict biological locks on top of those gates creates the opposite problem. Locking out every gene flagged in single-gene Tn-seq screens or locking all 99 starting KEGG modules treats noisy transposon calls as infallible and blocks the removal of dispensable sugar and anaerobic operons in glucose media, pushing heuristic searches into unmodeled housekeeping genes instead. Inside Yggdrisil, if a cut fails `FBA` or `RBA`, the failed state is logged in the graph and the agent backtracks to a viable ancestor. When `FBA` and `RBA` pass, however, the agent still checks RefSeq descriptions, KEGG orthology and module definitions, and Tn-seq calls in context, allowing it to remove 10 to 30 unneeded conditional modules while leaving core cellular machinery intact.

Alongside these strengths, LLMs and agents have clear weaknesses. While language models can make small jumps across known annotations and pathways, they struggle to make larger abductive leaps to genuinely new biological principles [30], and they have trouble holding competing or contradictory ideas in a single context window [31]. Our literature comparison reflects both points. Because *E. coli* K-12 MG1655 is one of the most studied organisms in biology, most of its gene functions, mutant phenotypes, and prior genome-reduction results were likely already present in pretraining alongside the local RefSeq, KEGG, and Tn-seq tools. At matched genome sizes, adding a precomputed Edison review or live Europe PMC search did not improve whole-cell survival over local tools alone, showing that pretrained knowledge paired with structured gene tables is already enough to navigate K-12 gene space. Instead, extra literature made the agents more cautious. Our deepest surviving designs, reduced by 2,318, 2,144, and 1,933 coding genes, came from the no-literature runs, whereas the Edison report and live paper searches surfaced conditional growth defects and synthetic-lethal warnings that accumulated in context and led agents to stop cutting earlier. Fast literature search will likely help much more in less-studied non-model microbes and industrial hosts, where curated metabolic models and genome-wide essentiality screens are still sparse.

Overall, our results show that LLMs, paired with harnesses and state graphs that track both passing and failing lineages, can be a practical and sample-efficient tool for biological design problems where hand-built heuristics fall short. Moving from these in silico designs toward living cells and other organisms, however, comes with important limitations of both the method and this study.

### Limitations of the study

One of the primary limitations of this study is that we do not build or test these genomes in the wet lab and rely solely on in silico validation. `vEcoli` models knockouts by setting coding-gene transcription to zero rather than excising DNA from the chromosome. Physical effects such as origin-to-terminus replication balance, chromosome organization, polar effects within operons, overlapping non-coding RNAs, and the 2,375 K-12 coding genes outside `vEcoli`'s active five-process model remain untested, which matters especially for ultra-deep cuts like the 2,318-deletion design (which removes 1,491 unmodeled genes).

As with all computational biological methods, agent-guided search is also limited by the quality of feedback signals and our understanding of gene functions. Unlike verifiable domains such as math and coding, agents are limited to existing literature and basic reasoning rather than deriving logic from first principles [30]. Genes of unknown function remain difficult for an agent to judge when the literature offers no additional clues. Such genes are prevalent in biology and make up roughly a third of the essential set in JCVI-syn3.0 [1]. Proprietary models also often trigger automated biosecurity refusals when agents ask questions about biology in general, restricting which models we are able to test or use in this framework [32]. Consequently, we used a single model, `Kimi K3.1 Pro`, which, while effective in our study, trails proprietary models on general benchmarks.

## Resource availability

### Lead contact

Further information and requests for resources should be directed to and will be fulfilled by the lead contact, Chris P. Barnes (christopher.barnes@ucl.ac.uk).

### Materials availability

This study did not generate new physical reagents or bacterial strains.

### Data and code availability

- The Yggdrisil search framework source code is publicly available under the MIT License (`https://github.com/McClain-Thiel/yggdrisil`; documentation at `https://mcclain-thiel.github.io/yggdrisil/`).
- The genome-minimization application code, frozen protocols, and comparison summaries are available at `https://github.com/McClain-Thiel/yggdrisil-minimal-ecoli`.
- Any additional information required to reanalyze the data reported in this paper is available from the lead contact upon request.

## Acknowledgments

This work was supported by the Encode: AI for Science Fellowship, powered by Pillar VC and the Advanced Research and Invention Agency (ARIA).

## Author contributions

Conceptualization, Methodology, Software, Investigation, Formal Analysis, Data Curation, Visualization, and Writing – Original Draft, M.T.; Supervision and Writing – Review & Editing, M.T. and C.P.B.

## Declaration of interests

The authors declare no competing interests.

## Declaration of generative AI and AI-assisted technologies in the writing process

The authors used generative AI assistants extensively to assist with outlining, drafting, editing, and formatting the manuscript text. After using these tools, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article. Separate from manuscript preparation, the use of language-model agents as part of the experimental methodology is described in STAR Methods.

## Figure titles and legends

![Figure 1. Yggdrisil state-graph framework and Phase 1 / Phase 2 genome-reduction setup](figures/figure1_setup.png)

**Figure 1. Yggdrisil state-graph framework and Phase 1 / Phase 2 genome-reduction setup.**  
**(A)** Yggdrisil search loop and persistent directed acyclic graph: each node stores a binary gene presence-absence array across the 4,290 *E. coli* K-12 coding genes, a coordinator Navigator agent selects an existing viable genome node (and in the live-literature arm dispatches a Europe PMC research subagent into shared memory), an Explorer agent inspects local bioinformatics tools and shared literature summaries to propose gene deletions, and the Runner evaluates and caches fast local checks including `FBA`, `RBA`, Tn-seq essentiality, and KEGG module completeness on each new candidate genome. Equivalent deletion sets merge onto a single node, and failed candidates stay in the graph so the Navigator can backtrack to earlier ancestors.  
**(B)** Experimental design separating in-loop search signals from post-search whole-cell evaluation in `vEcoli` across three replicate seeds for up to 20 divisions in unsupplemented M9 glucose. In Phase 1, the Yggdrisil agent using only local bioinformatics tools advances from `MS56` at 893 coding deletions to 1,030 coding deletions, with a 97.3% candidate pass rate across Phase 1 runs. In Phase 2, three agent configurations (`n = 10` runs each, 30 runs total) testing up to 100 candidate genomes per run and non-agent greedy, random, and Minesweeper baselines testing up to 2,000 candidate genomes (four unattended baselines, `n = 10` each, 40 runs total; and six baselines stopped at or below the 1,720-deletion ceiling, `n = 5` each, 30 runs total, set from the initial 15-run pre-repair agent mean of 1,720.4 deletions, compared with 1,734.9 across all 30 repaired agent runs) alongside an 84-genome size-window panel and 100-candidate blind block/Minesweeper controls, branch from that shared 1,030-deletion genome.  

![Figure 2. Phase 2 genome reduction and whole-cell division stability across Yggdrisil agent configurations](figures/figure2_agents.png)

**Figure 2. Phase 2 genome reduction and whole-cell division stability across Yggdrisil agent configurations.**  
**(A)** Total deleted coding genes and 3-seed `vEcoli` completed divisions across all 30 Phase 2 agent runs (`n = 10` per configuration across seeds 103 to 1117; Table S1) for no-literature, precomputed-literature, and live-literature configurations alongside `MG1655` and the shared 1,030-deletion starting control.  
**(B)** Trade-off between total deleted coding genes and mean completed divisions in `vEcoli` across all 30 Phase 2 agent finalists relative to `MS56` (20.8% [3]), `DGF-298` (35.6% [25]), and 40% pangenome VAE benchmarks, highlighting the 2,318-, 2,144-, and 1,898-deletion survivors that completed all 20 divisions across all three replicates.

![Figure 3. Benchmarking Yggdrisil agents against 2,000-candidate Minesweeper and greedy baselines](figures/figure3_benchmarks.png)

**Figure 3. Benchmarking Yggdrisil agents against 2,000-candidate Minesweeper and greedy baselines.**  
**(A)** Unattended 2,000-candidate runs with no deletion ceiling across 10 replicates per baseline: fraction of runs passing local `FBA` and `RBA` signals, 40/40, versus completing 20 divisions in `vEcoli`, 0/40, after stripping unmodeled genes to 3,065 to 3,511 mean deletions.  
**(B)** Comparison of Phase 2 Yggdrisil agents testing up to 100 candidate genomes across 10 runs per configuration against 2,000-candidate baselines stopped at or below 1,720 deletions across five runs per baseline (Table S2), showing mean completed divisions and 20-division survival counts across three `vEcoli` replicates (`†`, pathway-filtered greedy seed 59 required one strict `GLP_OPT` LP solver recovery event, `0/5` unassisted).

![Figure 4. Size-matched comparison of literature search strategies and block baselines across deletion windows](figures/figure4_literature_windows.png)

**Figure 4. Size-matched comparison of literature search strategies and block baselines across deletion windows.**  
Mean completed divisions in `vEcoli` and fraction of runs completing all 20 divisions across 84 unique frozen intermediate and terminal genomes (`252` candidate lineages, `2,088` candidate divisions; `2,208` total including 6 control lineages; Table S3) sampled from the initial five-seed search graphs across five deletion-size windows: 1,200 to 1,299, 1,450 to 1,549, 1,700 to 1,799, 1,950 to 2,049, and 2,150 or more deleted coding genes for the three Yggdrisil agent configurations and 2,000-candidate blind greedy and random block searches.

![Figure 5. Diversity of viable gene-deletion paths and whole-cell model coverage](figures/figure5_coverage.png)

**Figure 5. Diversity of viable gene-deletion paths and whole-cell model coverage.**  
**(A)** Cumulative coding-gene dispensability across the 4,290 *E. coli* K-12 coding genes: the 16 surviving Phase 2 agent finalists (1,272 to 2,318 deleted genes) collectively deleted 3,443 genes (80.3%, including 2,413 beyond the 1,030-gene Phase 1 start and leaving 847 retained), expanding to 3,630 genes (84.6%) across all 64 unique study-wide 20-division survivors (660 universally retained).  
**(B)** Percentage of genes deleted in the live-literature 1,898-deletion survivor and the no-literature 2,318-deletion survivor across all 4,290 *E. coli* K-12 coding genes, the 1,915-gene active `vEcoli` five-process functional panel, and the 1,197-gene panel shared with `EMine-737` [5].

![Figure 6. Environmental specialization, model-coverage audit, toxin-antitoxin coupling, and dilution arrest](figures/figure6_systems_biology.png)

**Figure 6. Systems biology of reduced genomes: environmental specialization, model-coverage audit, toxin-antitoxin coupling, and dilution arrest.**  
**(A)** Post-Phase-1 deletion frequencies across dispensable M9-glucose classes (55 anaerobic respiration/hydrogenase genes, 28 fimbriae/curli/biofilm genes, 75 non-glucose carbon operon genes, and 8 restriction/CRISPR genes) versus protected cellular machinery (65 core division/envelope genes, the 16-gene `Table S4` division/QC/isozyme panel, and 13 Complex I `nuoA` to `nuoN` subunits) comparing all 16 surviving Phase 2 agent finalists with the 30 stopped baselines (`≤1,720` deletions).  
**(B)** Three-compartment model-coverage audit across all 3,260 post-Phase-1 coding genes (`1,229` `iML1515` `FBA`-modeled, `440` `FBA`-blind `vEcoli`-only, and `1,591` unmodeled in both models), confirming no preferential agent skew toward `vEcoli`-unmodeled loci (`in_vecoli` was hidden from search tools).  
**(C)** Outcome breakdown whenever an intact chromosomal protein-coding toxin-antitoxin pair (`8` pairs intact at Phase 2 start; `7/8` unmodeled in `vEcoli`) was touched (`66` events in surviving agents vs. `83` in stopped baselines; complete-pair Fisher's exact `p = 1.3 × 10⁻¹⁰`).  
**(D)** Final-to-initial birth-mass ratios and arrest generations across replicate `vEcoli` lineages, comparing all 48 surviving Phase 2 agent lineages (mean 1.00-fold, range 0.85 to 1.29), 37 arresting Phase 2 agent lineages (mean 1.23-fold, up to 5.43-fold), and surviving baseline lineages (0.94 to 0.95-fold) against failing `<=1,720`-stopped baselines reaching a 3.9-fold mean and 26.9-fold maximum oversized birth-mass shift after 2 to 4 divisions in pathway-filtered greedy search.

## STAR Methods

### Key resources table

| REAGENT or RESOURCE | SOURCE | IDENTIFIER |
| :--- | :--- | :--- |
| **Deposited data** | | |
| *Escherichia coli* K-12 substr. MG1655 reference genome | Blattner et al. [15] | RefSeq: NC_000913.3; Assembly: GCF_000005845.2 |
| *E. coli* K-12 LB and M9 Tn-seq essentiality calls | Choe et al. [18] | DOI: 10.1128/msystems.00896-22 (Table S1) |
| KEGG Orthology and pathway module definitions | Kanehisa and Goto [20]; Takami et al. [21] | `https://www.kegg.jp/kegg/` |
| *E. coli* genome-scale metabolic model *i*ML1515 | Monk et al. [19] | BiGG: iML1515 |
| *E. coli* K-12 wild-type RBA model | Bulović et al. [23] | RBA-models commit `973f00e0` |
| Published reduced-genome records and assemblies (MDS42, MS56, DGF-298, D33a, D37c16, D41c) | Pósfai et al. [2]; Park et al. [3]; Hirokawa et al. [25]; Kotaka et al. [24] | GenBank: AP012306, CP127119.1, AP027453.1, AP027460.1, AP027461.1; Park et al. [3] Table S3 |
| Yggdrisil *E. coli* genome-reduction application, protocols, and evaluation summaries | This study | `https://github.com/McClain-Thiel/yggdrisil-minimal-ecoli` |
| **Software and algorithms** | | |
| Yggdrisil persistent state-graph framework | This study; Russell and Norvig [7]; Hart et al. [8] | `https://github.com/McClain-Thiel/yggdrisil` (v0.1.0) |
| Google Agent Development Kit (ADK) | Google [16] | `https://github.com/google/adk-python` (PyPI: google-adk v2.13.0) |
| COBRApy | Ebrahim et al. [22] | PyPI: cobra v0.32.1 |
| RBApy and RBAtools | Bulović et al. [23] | RBApy v3.0.3; RBAtools v2.0.1 |
| *E. coli* Whole-Cell Model (`vEcoli`) | Macklin et al. [17] | Commit `b2078bd8e226c5d319bb9ddaa10a1f2f1fcfdbbc` |
| Language model (`Kimi K3.1 Pro`) | Moonshot AI (via OpenRouter routed to DeepInfra `bf16`, and Amazon Bedrock) | Model IDs: `moonshotai/kimi-k3.1-pro`; `bedrock:global.moonshotai.kimi-k3.1` |
| Scientific literature synthesis service | Edison Scientific | PaperQA3 pre-search report (cutoff 2026-11-08) |

### Experimental model and study participant details

All computational experiments modeled the 4,290 canonical protein-coding genes (`b`-number locus tags) of *Escherichia coli* K-12 substr. MG1655 (RefSeq NC_000913.3, 4,641,652 bp) [15] under unsupplemented aerobic M9 minimal glucose conditions at 37 °C. Phase 1 started from the MS56 coding deletion set (893 deleted genes) [3] and produced a validated 1,030-deletion genome (retaining 99 of 112 wild-type KEGG modules) from which all Phase 2 comparative searches branched.

### Method details

#### Yggdrisil state-graph search framework

We built Yggdrisil as a lightweight, open-source Python framework, v0.1.0 for Python 3.11+, for agentic optimization over persistent state graphs, drawing on classic state-space search [7, 8]. Source code and documentation are available under the MIT License at `https://github.com/McClain-Thiel/yggdrisil` and `https://mcclain-thiel.github.io/yggdrisil/`. Yggdrisil is designed strictly as a domain-agnostic search substrate rather than a general agent framework or biology library: domain representations, simulators, and biological tools remain in user code, while Yggdrisil keeps domain states, feedback signals, and search decisions cleanly separated.

Users define a search problem by specifying an initial state, a deterministic transition function that applies an action to a state, and an identity key for each state. States hold only the candidate design itself, without prompts, transcripts, or scores. Because state identity depends only on the design, equivalent designs reached through different sequences of actions automatically merge into the same node in a persistent SQLite directed acyclic graph (DAG). Transitions between states are stored separately from the history of search attempts, and each proposed move is logged with its originating decision and outcome as created, reused, validation failure, or skipped at a candidate limit. Every valid candidate, including designs that fail in-loop checks, stays in the graph together with its cached signal results, allowing policies to diagnose dead ends and branch from earlier ancestors without repeating calculations.

Search policies receive a read-only view of the graph and current run status, and return proposed actions without modifying the graph directly. Because every policy uses this same interface, random baselines, heuristic algorithms, and AI agents can be compared on the exact same problem, feedback signals, and search graph. For agentic search, Yggdrisil splits search control into two roles. A **Navigator** inspects existing states, open branches, and notes left by earlier steps to choose which parent state to expand next, including revisiting earlier ancestors when a branch stalls. An **Explorer** then examines that parent state, its history, and its recorded signals, queries user-provided tools, and returns structured action proposals along with a short note summarizing what it tried and learned. Agent invocations run through Google Agent Development Kit (ADK) [16] with SQLite session persistence, schema-checked structured outputs, recoverable feedback on invalid tool arguments, and hard per-step and per-run limits on model requests, tool calls, and token usage, saving full reasoning and tool traces alongside each decision.

The runner drives the search loop from start to finish (Figure 1A). It initializes the starting state, computes its search-time feedback signals, asks the policy for proposals, validates and applies each action to update the graph, and caches signal outputs on newly reached states by state identity, signal name, version, and configuration hash so duplicate candidates are not recomputed. Search stops when a run hits user-defined limits on candidate states, steps, wall time, or inference budget, or when the policy returns no further proposals. Independent SQLite commits at each step boundary enable clean resumption after interruptions, reconciling pending events and backfilling incomplete states, and graphs can be inspected live via `yggdrisil inspect` or exported to JSON, GraphML, and NetworkX.

#### Phase 1 and Phase 2 genome-reduction formulation

We framed *E. coli* genome reduction as state-graph search over the 4,290 canonical protein-coding `b`-number locus tags of *E. coli* K-12 MG1655 [15]. Each state is the binary presence-absence array across those 4,290 coding genes, stored canonically as the immutable set of deleted `b`-numbers, making deletion order irrelevant, and each action removes 1 to 100 currently retained genes.

Removing well-characterized K-12 mobile elements, cryptic prophages, insertion sequences, and flagellar clusters is relatively forgiving, as shown by engineered strains such as MDS42, with about 14% removed [2], and MS56 [3]. We projected MS56 onto our 4,290-gene `NC_000913.3` coding registry by extracting the 1,005 deleted `b`-number locus tags reported in Supplementary Table S3 of Park et al. [3] and retaining the 893 canonical protein-coding `b`-numbers, or 20.8% of the registry, while excluding non-coding RNAs, pseudogenes, and retired locus tags. In Phase 1, starting from those 893 MS56 coding deletions, we ran the no-literature Yggdrisil agent across three 50-candidate runs; 146 of 150 proposed candidates, or 97.3%, passed both `FBA` and `RBA`, and the deepest trajectory accepted 49 of 50 candidates and removed 137 additional coding genes to reach 1,030 total deletions, keeping 99 of 112 wild-type KEGG modules intact while already missing 53 genes called essential in both LB and M9 by Choe et al. [18]. Even past this point, 100-candidate Minesweeper runs advancing from 1,030 to 1,080 to 1,130 deletions succeeded in 19 of 20 runs. In Phase 2, we branched all comparative agent and baseline runs from this shared, validated 1,030-deletion Phase 1 genome so that search steps focused on deeper deletions where failures emerge. Both wild-type MG1655 and the 1,030-deletion Phase 1 genome completed 20 divisions across all control lineages in every `vEcoli` evaluation batch, and every Phase 2 method inherited the 1,030-deletion starting node without counting against its candidate limit.

#### Search-time feedback signals and RBA floor calibration

During search, each newly reached candidate genome returns five local feedback signals:

1. **Genome size:** Deleted and remaining coding genes out of the 4,290-gene registry.
2. **Flux balance analysis (FBA):** Steady-state growth on `iML1515` across 1,513 mapped genes out of 1,516 model genes and 2,712 reactions, including 651 pure-`OR` isozyme reactions [19], using `COBRApy` `v0.32.1` [22] under aerobic M9 minimal glucose, reporting solver status and predicted growth rate in `h⁻¹`.
3. **Resource balance analysis (RBA):** Proteome and cellular-machinery allocation using `RBApy` `v3.0.3` and `RBAtools` `v2.0.1` on the *E. coli* K-12 RBA model across 1,441 mapped genes and 8,378 constraints with a wild-type maximum of `0.599 h⁻¹` [23], testing feasibility at a `0.10 h⁻¹` growth floor.
4. **Experimental gene essentiality:** LB and M9 glucose Tn-seq calls and insertion indices (`ecIPKM`) from Choe et al. [18], categorized as `Essential`, `Conditionally essential`, `Nonessential`, `Ambiguous`, or `Unknown`.
5. **KEGG module completeness:** Boolean `AND`/`OR` completeness across 112 wild-type KEGG pathway modules, 99 of which start intact in the Phase 1 genome [20, 21].

All five signals are saved on every candidate node and shown directly to the agent, which decides where to explore next and which genes to remove. Across agents, block baselines, and Minesweeper, parent expansion is restricted to nodes with positive `FBA` growth above `0 h⁻¹` and feasible `RBA` at or above `0.10 h⁻¹` so searches do not build further cuts onto steady-state-infeasible states, while failed nodes remain visible in the graph so agents can inspect why they failed and backtrack. Before launching Phase 2 searches, we calibrated this `0.10 h⁻¹` RBA growth floor on two wet-lab reduced-genome controls, MDS42 [2] and MS56 [3], alongside an earlier FBA-only design: all three showed positive FBA growth, whereas adding the `0.10 h⁻¹` RBA requirement accepted both MDS42 and MS56 while rejecting the degenerate FBA-only genome. For sequenced reduced assemblies including MDS42, DGF-298 at 2,991,126 bp, noting the known `SK_gcald_c` glycolaldehyde sink discrepancy in `iML1515` [25], and rich-medium evolved strains D33a, D37c16, and D41c down to 2,600,243 bp [24], coding-gene deletion projections were derived by `minimap2` whole-genome alignment (`asm5` preset, mapping quality at least 20) against `NC_000913.3`, marking coding genes wholly contained within unaligned reference intervals of at least 1,000 bp; without rich AM3 media or evolved compensatory alleles, D41c arrested after 1 division in unsupplemented M9 `vEcoli` [24]. When a search terminates, one finalist is frozen from its graph before whole-cell evaluation by selecting the candidate passing both FBA and RBA with the most deleted genes, breaking ties by FBA growth rate and ascending state hash.

#### Post-search whole-cell evaluation in vEcoli

After each search terminated, we evaluated the nominated genomes in `vEcoli` pinned at commit `b2078bd8e226c5d319bb9ddaa10a1f2f1fcfdbbc` [17], which was never queried during search (Figure 1B). Simulations ran in unsupplemented aerobic M9 minimal glucose minus amino acids with `operons=False` and `single_daughters=True`. For every deleted coding gene, de novo transcription was disabled by zeroing `rna_synth_prob`, `rna_expression`, `exp_free`, `exp_ppgpp`, `basal_prob`, `attenuation`, and `delta_prob`, verified prior to simulation launch. Each nominated genotype was simulated across three independent replicate seeds, `101`, `211`, and `307`, for up to 20 generations with a `10,800 s` wall-time cap per cell cycle, requiring roughly 5 to 6 h of wall time per 20-generation lineage. We recorded completed divisions per lineage as a continuous stability measure alongside 20-generation survival across all three replicates, `reached_max_generations`, biological growth arrest, `nondivision_max_duration`, and numerical crashes, `model_exception`. Any linear-program numerical recovery steps (`GLP_OPT` with finite `KKT ≤ 10⁻⁷`) were latched and logged per cell; zero cells required recovery across all 30 Phase 2 agent finalists (90 candidate lineages), and one cell required recovery across the 1,720-deletion-capped baseline comparisons in `greedy_block_annotated_safe` seed 59.

#### Agent configurations, literature conditions, and non-agent baselines

In all Phase 2 agent runs, both the Navigator and the Explorer ran `Kimi K3.1 Pro` with low reasoning effort (`reasoning_effort = low`), `8,000` maximum output tokens, `open_set` width `active_width = 12` with `parents_per_step = 1`, `max_actions = 2`, up to `100` genes per action, `max_model_requests = 12`, `max_tool_calls = 8`, and `max_gene_inspections = 200`; this model was selected because it handled benign bacterial gene-deletion prompts without false-positive safety refusals. At each step, the Navigator maintained a persistent written plan, reviewed candidate genomes in the graph, and selected one viable parent state to expand; the Explorer then inspected gene annotations and pathway context using local bioinformatics tools (`resolve_gene_ids`, `inspect_genes`, `inspect_kegg_module`, `analyze_deletion_bundle`, `get_deleted_genes`, and `deletion_delta`) and proposed up to two deletion sets. Full Navigator, Explorer, and research-subagent system prompts, structured output and tool schemas (`prompt_version = 22` in `orig5` and `23` in `exp5` with identical active instructions), the verbatim frozen Edison report, and an annotated `StateNode` and step walkthrough are provided in Supplemental Information (Notes S1 to S3; Tables S1 to S4) and the application repository. Across Phase 2, we ran 10 independent search seeds per configuration (30 runs total) under per-run limits of 100 new candidate genomes, 750 steps, 6 h active wall time, and a fixed per-run token and inference usage cap: five initial seeds (`103`, `227`, `349`, `461`, and `587`) ran via OpenRouter routed to `deepinfra/bf16` (`moonshotai/kimi-k3.1-pro`) and five expansion seeds (`701`, `809`, `911`, `1013`, and `1117`) ran via Amazon Bedrock Flex tier in `us-east-1` (`global.moonshotai.kimi-k3.1`). Deletion depth, `vEcoli` division counts, and 20-division survival did not differ between the OpenRouter/DeepInfra and Bedrock five-seed batches (1,773.6 vs. 1,696.3 mean deletions, Mann–Whitney *U* p = 0.46; 12.9 vs. 14.6 mean divisions, p = 0.51; 7/15 vs. 9/15 survival, Fisher's exact p = 0.72). The three configurations differed as follows:

1. **No literature:** The agent uses only the local bioinformatics tools querying gene symbols, names, and RefSeq product descriptions, Choe et al. Tn-seq essentiality calls and `ecIPKM` insertion indices, `iML1515` metabolic-model membership, and KEGG Orthology and pathway module definitions; all 10 runs reached 100 candidates.
2. **Precomputed literature:** The agent receives the same local bioinformatics tools plus an immutable cited literature synthesis generated once by Edison Scientific (`job-futurehouse-paperqa3`, cutoff November 8, 2026) summarizing published *E. coli* genome reductions, dispensable M9 glucose pathways, and synthetic-lethal gene pairs, provided in the Navigator prompt and shared session state with memory isolated across runs; all 10 runs reached 100 candidates.
3. **Live literature:** The agent receives the local bioinformatics tools and the precomputed Edison report, and the Navigator can also invoke an isolated research subagent (`search_literature` and `read_literature`) to query Europe PMC papers during the run. Seeds 349, 701, and 1013 reached the full 100-candidate limit; seeds 227, 809, 911, and 1117 stopped cleanly at their per-run token and inference usage limit at 78, 88, 85, and 80 candidates; and seeds 103, 461, and 587 in the initial OpenRouter/DeepInfra batch initially hit provider or validation interrupts at 49, 2, and 21 candidates and were resumed from their saved SQLite and ADK checkpoints along the same trajectories to 91, 56, and 49 candidates prior to final `vEcoli` validation (averaging 82.7 realized candidates across all 10 runs).

We compared these three agent configurations against six non-agent baselines run from the same 1,030-deletion Phase 1 genome under a 2,000-candidate limit (Figure 1B; Table 1). We used a 2,000-candidate limit because initial 100-candidate baseline runs added only 10 to 100 deletions beyond the 1,030-gene Phase 1 start, as unguided 50- to 100-gene blocks routinely hit FBA- or RBA-essential genes. The six baselines comprised: (i) blind **greedy block** with neighborhood width 8 and **random block** with width 1 testing seeded deletion blocks of sizes 100, 50, 25, 10, 5, and 1, alongside **blind Minesweeper**, our adaptation of staged chromosomal divide-and-conquer search [4, 5]; (ii) **M9-filtered greedy block** and **M9-filtered Minesweeper**, which restrict deletions to genes not called essential or conditionally essential in M9 glucose by Choe et al. [18]; and (iii) **pathway-filtered greedy block**, which combines M9 nonessentiality filtering with strict preservation of all 99 starting KEGG pathway modules. In our Minesweeper implementation (`MinesweeperPolicy`), remaining allowed coding genes are ordered by chromosomal start coordinate on `NC_000913.3` and partitioned into contiguous segments of up to 100 genes using a seed-determined first-segment offset of 1 to 100 genes. Stage 1 tests each segment individually from the 1,030-deletion starting genome at up to eight proposals per step and recursively bisects any `FBA`- or `RBA`-failing segment larger than 10 genes into left and right halves. Stage 2 sorts viable segments from largest to smallest and greedily accumulates compatible deletions along three parallel chains initialized from the three largest viable segments, after which Stage 3 devotes any remaining candidate budget to greedy block refinement across block sizes of 25, 10, 5, and 1 genes at width 8 from the deepest feasible genome.

#### Stopped-baseline and size-bucketed evaluation cohorts

To compare baselines and agents at matched genome sizes and separate deletion size from literature access without new model calls, we ran two additional `vEcoli` evaluation cohorts. First, we stopped the 2,000-candidate baseline trajectories at 1,720 or fewer total deletions, frozen prospectively as the floored mean of the initial 15 pre-repair Phase 2 agent finalists (1,720.4 deletions, compared with 1,734.9 across all 30 repaired finalists), yielding 1,405 to 1,720 deletions across five seeds per baseline. Second, we evaluated a retrospective panel of 84 unique frozen genotypes, spanning 252 candidate lineages plus 6 control lineages and 2,208 completed divisions, sampled across five deletion-size windows (1,200 to 1,299, 1,450 to 1,549, 1,700 to 1,799, 1,950 to 2,049, and 2,150 or more deletions) from the initial five-seed agent and 2,000-candidate block search graphs after deduplicating identical genotypes across arms.

### Quantification and statistical analysis

Statistical summaries treat independent search seeds (`n = 10` per Phase 2 agent configuration, `N = 30` pooled; `n = 10` per unattended baseline, `N = 40` pooled; and `n = 5` per stopped baseline, `N = 30` pooled across all six baselines and `N = 20` across the four Minesweeper and informed greedy baselines) as the unit of replication and the three `vEcoli` simulation seeds (`101`, `211`, `307`) as technical replicates of each genotype. For each arm, we report mean completed divisions across all replicate lineages, mean and SD (and median and range) of deleted coding genes, and the fraction of runs completing all 20 divisions across all three seeds alongside Wilson 95% confidence intervals. Group comparisons use two-sided Fisher's exact tests for 20-division survival, two-sided Mann–Whitney *U* tests for pairwise continuous comparisons, and Kruskal–Wallis tests across the three literature arms. Statistical power was evaluated at two-sided `α = 0.05` using exact unconditional Fisher's exact power and 50,000-trial Monte Carlo Mann–Whitney *U* simulations calibrated against exact rank-sum critical values. Expanding each agent configuration from `n = 5` to `n = 10` increased arm-level Fisher power against `0%` unattended baselines at 60%–70% survival from 33.7%–52.8% to 83.4%–95.3% (36.7% at 40% survival; `≥80%` power for survival rates `≥58.1%`) and raised Mann–Whitney *U* power at standardized shift `d = 1.40` from 38.2% to 80.2% (`95.1%` at `d = 1.80`). Across the pooled 30-run agent cohort, exact Fisher power reaches >99.9% against unattended 2,000-candidate baselines (`N = 40`), 98.3% against all 30 stopped baselines, and 90.6% against the 20 Minesweeper and informed greedy stopped baselines, whereas binary survival contrasts between agent configurations at `n = 10` versus `n = 10` require a 59 to 68 percentage-point gap for 80% power. Post-hoc gene-set comparisons across `vEcoli`-evaluated genomes audited unique dispensable coding loci across the 16 surviving Phase 2 agent finalists (3,443 unique genes removed) as well as all 201 evaluated genotypes including all 64 unassisted 20-division survivors (3,630 unique genes), functional-panel overlap against the 1,915-gene active `vEcoli` five-process set and the 1,197-gene Minesweeper panel [5], deletion frequencies across curated condition-specific catabolic operons, `FBA`/`RBA`-unmodeled cell-division and envelope factors, ribosome and tRNA quality-control genes, dominant isozymes, and Complex I (`nuoA` to `nuoN`) gene sets across all 16 surviving Phase 2 agent finalists versus the 18 failing informed baselines (Table S4), and per-lineage final-to-initial birth-mass ratios in `vEcoli`.

## References

1. Hutchison, C.A., III, et al. (2016). Design and synthesis of a minimal bacterial genome. *Science* 351, aad6253. https://doi.org/10.1126/science.aad6253
2. Pósfai, G., et al. (2006). Emergent properties of reduced-genome *Escherichia coli*. *Science* 312, 1044–1046. https://doi.org/10.1126/science.1126439
3. Park, M.K., Lee, S.H., Yang, K.S., Jung, S.-C., Lee, J.H., and Kim, S.C. (2014). Enhancing recombinant protein production with an *Escherichia coli* host strain lacking insertion sequences. *Appl. Microbiol. Biotechnol.* 98, 6701–6713. https://doi.org/10.1007/s00253-014-5739-y
4. Rees-Garbutt, J., Chalkley, O., Landon, S., Purcell, O., Marucci, L., and Grierson, C. (2020). Designing minimal genomes using whole-cell models. *Nat. Commun.* 11, 836. https://doi.org/10.1038/s41467-020-14545-0
5. Gherman, I.M., Sharma, K., Rees-Garbutt, J., Pang, W., Abdallah, Z.S., Gorochowski, T.E., Grierson, C.S., and Marucci, L. (2025). Accelerated design of *Escherichia coli* reduced genomes using a whole-cell model and machine learning. *Cell Syst.* 16, 101392. https://doi.org/10.1016/j.cels.2025.101392
6. Shcherbakova, A., Sharma, K., Chen, Y., Grierson, C.S., Marucci, L., Buchan, D., and Barnes, C.P. (2024). Designing minimal *E. coli* genomes using variational autoencoders. *bioRxiv*. https://doi.org/10.1101/2024.10.22.619620
7. Russell, S., and Norvig, P. (2021). Artificial Intelligence: A Modern Approach, 4th edn (Pearson).
8. Hart, P.E., Nilsson, N.J., and Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Trans. Syst. Sci. Cybern.* 4, 100–107. https://doi.org/10.1109/TSSC.1968.300136
9. Yao, S., et al. (2023). Tree of Thoughts: deliberate problem solving with large language models. *Adv. Neural Inf. Process. Syst.* 36, 11809–11822. https://doi.org/10.52202/075280-0517
10. Zhou, A., Yan, K., Shlapentokh-Rothman, M., Wang, H., and Wang, Y.-X. (2024). Language agent tree search unifies reasoning, acting, and planning in language models. *Proc. 41st Int. Conf. Mach. Learn. (ICML)*, PMLR 235, 62138–62160.
11. Yamada, Y., et al. (2025). The AI Scientist-v2: workshop-level automated scientific discovery via agentic tree search. *arXiv*, arXiv:2504.08066.
12. Qi, C., et al. (2026). Artificial intelligence agents for biological research: a survey. *Brief. Bioinform.* 27, bbag075. https://doi.org/10.1093/bib/bbag075
13. Duan, H., et al. (2025). Measuring scientific capabilities of language models with a systems biology dry lab. *Adv. Neural Inf. Process. Syst.* 38 (Datasets and Benchmarks Track). arXiv:2507.02083
14. Roohani, Y.H., Lee, A.H., Huang, Q., Vora, J., Steinhart, Z., Huang, K., Marson, A., Liang, P., and Leskovec, J. (2025). BioDiscoveryAgent: an AI agent for designing genetic perturbation experiments. *Int. Conf. Learn. Represent. (ICLR)*. arXiv:2405.17631
15. Blattner, F.R., et al. (1997). The complete genome sequence of *Escherichia coli* K-12. *Science* 277, 1453–1462. https://doi.org/10.1126/science.277.5331.1453
16. Google (2026). Agent Development Kit (ADK) for Python, v2.13.0. GitHub. https://github.com/google/adk-python
17. Macklin, D.N., et al. (2020). Simultaneous cross-evaluation of heterogeneous *E. coli* datasets via mechanistic simulation. *Science* 369, eaav3751. https://doi.org/10.1126/science.aav3751
18. Choe, D., et al. (2023). Revealing causes for false-positive and false-negative calling of gene essentiality in *Escherichia coli* using transposon insertion sequencing. *mSystems* 8, e00896-22. https://doi.org/10.1128/msystems.00896-22
19. Monk, J.M., et al. (2017). *i*ML1515, a knowledgebase that computes *Escherichia coli* traits. *Nat. Biotechnol.* 35, 904–908. https://doi.org/10.1038/nbt.3956
20. Kanehisa, M., and Goto, S. (2000). KEGG: Kyoto Encyclopedia of Genes and Genomes. *Nucleic Acids Res.* 28, 27–30. https://doi.org/10.1093/nar/28.1.27
21. Takami, H., et al. (2012). Evaluation method for the potential functionome harbored in the genome and metagenome. *BMC Genomics* 13, 699. https://doi.org/10.1186/1471-2164-13-699
22. Ebrahim, A., Lerman, J.A., Palsson, B.O., and Hyduke, D.R. (2013). COBRApy: COnstraints-Based Reconstruction and Analysis for Python. *BMC Syst. Biol.* 7, 74. https://doi.org/10.1186/1752-0509-7-74
23. Bulović, A., et al. (2019). Automated generation of bacterial resource allocation models. *Metab. Eng.* 55, 12–22. https://doi.org/10.1016/j.ymben.2019.06.001
24. Kotaka, Y., Hashimoto, M., Lee, K.-I., and Kato, J.-I. (2023). Mutations identified in engineered *Escherichia coli* with a reduced genome. *Front. Microbiol.* 14, 1189877. https://doi.org/10.3389/fmicb.2023.1189877
25. Hirokawa, Y., et al. (2013). Genetic manipulations restored the growth fitness of reduced-genome *Escherichia coli*. *J. Biosci. Bioeng.* 116, 52–58. https://doi.org/10.1016/j.jbiosc.2013.01.010
26. Swanson, K., Wu, W., Bulaong, N.L., Pak, J.E., and Zou, J. (2025). The Virtual Lab of AI agents designs new SARS-CoV-2 nanobodies. *Nature* 646, 716–723. https://doi.org/10.1038/s41586-025-09442-9
27. Qu, Y., Huang, K., Yin, M., et al. (2026). CRISPR-GPT for agentic automation of gene-editing experiments. *Nat. Biomed. Eng.* 10, 245–258. https://doi.org/10.1038/s41551-025-01463-z
28. Huang, K., Zhang, S., Wang, H., et al. (2026). Autonomous biomedical research with an artificial intelligence agent. *Science* 393, adz4351. https://doi.org/10.1126/science.adz4351
29. OpenAI (2026). GPT-6 as a universal foundation model for protein biology: beyond specialized models. OpenAI preprint. https://openai.com/index/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities/
30. Zahavy, T. (2026). Position: LLMs can't jump. *Proc. 43rd Int. Conf. Mach. Learn. (ICML)*, PMLR 306, 172863–172872.
31. Xie, J., Zhang, K., Chen, J., Lou, R., and Su, Y. (2024). Adaptive chameleon or stubborn sloth: revealing the behavior of large language models in knowledge conflicts. *Int. Conf. Learn. Represent. (ICLR)*. https://openreview.net/forum?id=auKAUJZMO6
32. Li, N., Pan, A., Gopal, A., et al. (2024). The WMDP benchmark: measuring and reducing malicious use with unlearning. *Proc. 41st Int. Conf. Mach. Learn. (ICML)*, PMLR 235, 28525–28550.

---

# Supplemental Information

**Title:** Agentic deep genome reduction in *Escherichia coli*  
**Authors:** McClain Thiel¹ and Chris P. Barnes¹  
**Affiliation:** ¹Department of Cell and Developmental Biology, University College London, London, UK  

---

## Contents

- **Supplemental Note S1.** Recorded `StateNode` and Step-51 Decision Walkthrough (`no_retrieval` Seed `227`)
- **Supplemental Note S2.** Frozen Agent System Prompts, Output Schemas, and Bioinformatics Tool Specifications
- **Supplemental Note S3.** Precomputed Edison Scientific `PaperQA3` Literature Synthesis Provenance
- **Table S1.** Per-run Phase 2 Agent Outcomes Across All 30 Search Replicates (Related to Figure 2 and Table 1)
- **Table S2.** Phase 2 Non-Agent Baseline Cohorts (`100`-Candidate, `≤1,720`-Stopped, and Unattended `2,000`-Candidate Runs; Related to Figure 3 and Table 1)
- **Table S3.** Size-Window Whole-Cell Survival and Mean Divisions Across `84` Frozen Genotypes (Related to Figure 4)
- **Table S4.** Gene-Level Deletion Frequencies Across Curated Functional Categories in Surviving Phase 2 Agents (`n = 16`) vs. Failing Informed Baselines (`n = 18`) (Related to Figure 6)

*Machine-readable CSV versions of Tables S1–S4 are provided in [`data/tables/`](data/tables/), with campaign-level S3/W&B provenance in [`data/provenance/campaigns.csv`](data/provenance/campaigns.csv) and documentation in [`data/README.md`](data/README.md).*

---

## Supplemental Note S1. Recorded `StateNode` and Step-51 Decision Walkthrough (`no_retrieval` Seed `227`)

To illustrate how Yggdrisil separates immutable domain states, agent tool traces, and cached evaluator evidence, we document Step `51` of the `no_retrieval` Seed `227` trajectory (`search-replication-20261109-no-retrieval-seed-227`; preserved graph SHA-256 `eaa5799bff9a96f0993062389a7576b44a011a120e91b8fe86df6dc8439eb7fe`), which produced the study's deepest 20-division survivor at `2,318` deleted coding genes (`54.03%`).

### S1.1 Graph Transition Identifiers

- **Parent `StateNode` (`2,307` coding deletions):** `e3b5867f4d66802bd242709ec61320f8beb8280478bd34d189d757c59cfe97a2`
- **Child finalist `StateNode` (`2,318` coding deletions):** `eabc96e1c0cc223820f530f43188aa0f4113ad3516d89d7758fafd6158f85bba`
- **Canonical `Edge` (`parent -> child` at Step `51`):** `6d4465b2f6f8b77402cec6d2c06f9d30976f6002ac77b87ccddd1366bc396edc`
- **Explorer `DecisionRecord`:** `9967aa8a0eeec3bb8f3d7cef1757bfa9610a66d86f0fad743e75ec84b7962264` (`model = openrouter:moonshotai/kimi-k3.1-pro`)

### S1.2 Recorded Decision and Tool-Call Progression

1. **Navigator delegation:** From the `2,307`-deletion parent (`e3b5867f...`), the Navigator requested two disjoint `10–30`-gene candidate bundles strictly outside `iML1515` with nonessential LB and M9 Tn-seq calls, instructing the Explorer to keep bundles smaller rather than padding with risky loci.
2. **Bounded identifier resolution (`resolve_gene_ids`):** The Explorer first passed `105` `b`-numbers to `resolve_gene_ids`, triggering Yggdrisil's recoverable validation guard (`ToolInputError: "identifiers must contain 1 to 100 entries"`). The Explorer recovered in the next request by querying bounded batches (`1–100` entries), filtering out already-deleted or retired locus tags via `remaining_gene_ids`.
3. **Gene annotation screening (`inspect_genes`):** Screening candidates such as `b0322` (`yahH`), `b0369` (`hemB`), `b0381` (`ddlA`), `b0385` (`dgcC`), and `b0386` (`proC`), the Explorer excluded `hemB` (LB/M9 essential), `proC` (conditionally essential in M9), `queA`, and `tgt`.
4. **Bundle pre-check (`analyze_deletion_bundle`):** Checking the second disjoint candidate set (`b0416, b0435, b0437, b0440, b0441, b0443, b0460, b0464, b0472, b0476, b0479`) confirmed `2,318` cumulative deletions (`653` in `iML1515`, `1,665` unmodeled), `88` complete / `24` broken KEGG modules (unchanged from the parent), and `53` inherited essential Tn-seq calls (`0` newly added essential calls).
5. **Structured proposals (`actions` and recorded Explorer `note`):**
   - *Action 1 (`8` genes -> `2,315` deletions):* `b0385` (`dgcC`), `b0390` (`aroM`), `b0391` (`ppnP`), `b0396` (`araJ`), `b0397` (`sbcC`), `b0398` (`sbcD`), `b0399` (`phoB`), `b0400` (`phoR`).
   - *Action 2 (`11` genes -> `2,318` deletions):* `b0416` (`nusB`), `b0435` (`bolA`), `b0437` (`clpP`), `b0440` (`hupB`), `b0441` (`ppiD`), `b0443` (`fadM`), `b0460` (`hha`), `b0464` (`acrR`), `b0472` (`recR`), `b0476` (`aes`), `b0479` (`fsr`).
   - *Verbatim Explorer note:* `"Two disjoint fresh bundles from parent e3b5867f…; all 19 genes were confirmed present, measured NE in both LB and M9, without disagreement/conflict, and strictly outside iML1515. ... ACTION 2: b0416/nusB, b0435/bolA, b0437/clpP, b0440/hupB, b0441/ppiD, b0443/fadM, b0460/hha, b0464/acrR, b0472/recR, b0476/aes, b0479/fsr; every candidate has 0 module memberships. Predicted cumulative state: 2318 deletions, 1972 remaining, 88 complete/24 broken modules (unchanged). Bundles are smaller than the requested ranges because only these candidates passed the stringent evidence/function filters in the focused screen; queA/tgt and other translational or central/modeled hits were withheld. The actions are independent alternatives, not an assertion of cross-branch joint feasibility. These are screening proposals only, not claims of laboratory viability or global novelty."`

### S1.3 Cached Search-Time `EvaluationRecord`s and Held-Out `vEcoli` Result

After materializing `eabc96e1...`, the Yggdrisil Runner independently computed and cached five `EvaluationRecord` entries:
- **`genome_size`:** `genes_deleted = 2318`, `genes_remaining = 1972`
- **`fba`:** `feasible = True`, `growth_rate = 0.72694 h⁻¹`, `solver_status = "optimal"`
- **`resource_allocation` (`RBA`):** `feasible_at_growth_floor = True` (`growth_rate_floor_h = 0.1`, `repository_wild_type_max_growth_rate_h = 0.59868`)
- **`module_retention`:** `n_complete = 88`, `n_broken = 24`
- **`essentiality`:** `nonessential = 2170`, `unknown = 58`, `essential = 53` (all inherited from the Phase 1 root), `ambiguous = 26`, `conditionally_essential = 11`

In post-search held-out whole-cell evaluation (`vEcoli`, commit `b2078bd8e226c5d319bb9ddaa10a1f2f1fcfdbbc`), `eabc96e1...` completed **`[20, 20, 20]`** divisions across seeds `101`, `211`, and `307` with **`0`** linear-program solver recovery events.

---

## Supplemental Note S2. Frozen Agent System Prompts, Output Schemas, and Tool Specifications

In Phase 2, the initial five-seed batch (`orig5`) recorded `prompt_version = 22` and the expansion batch (`exp5`) recorded `prompt_version = 23`, with character-for-character identical active Navigator, Explorer, and research-subagent system instructions, Google ADK `v2.13.0`, `reasoning_effort = low`, `max_output_tokens = 8,000` (Explorer and Navigator), `active_width = 12`, `parents_per_step = 1`, `max_actions = 2`, `bundle_size = 100`, `max_model_requests = 12`, `max_tool_calls = 8`, and `max_gene_inspections = 200`.

### S2.1 Navigator System Instructions and `Plan` Output Schema

```text
Minimize the MG1655-derived starting genotype specified in the experiment goal. Choose existing viable states and delegate direct deletion proposals to the explorer. Learn from actual evaluated outcomes. Select at most 1 parents per turn; each explorer proposes at most 2 actions deleting at most 100 genes. Keep a persistent plan describing evidence, uncertainty, open questions and next steps. Published reductions may guide targets; never replace the experiment's starting genotype. Extend beyond published targets. The initial dossier is prose, not a structured deletion set. Use compare_saved_gene_set only for listed documents with metadata.gene_ids and reference NC_000913.3. Never invent document keys. Read the dossier for guidance and let the explorer resolve its candidate identifiers and compute deletion deltas. Your job is to choose a parent and strategy; delegate detailed gene screening to the explorer.
[No-literature and precomputed-report arms:] External retrieval is disabled.
[Live-literature arm:] Read the initial dossier when present. Use research_literature to search Europe PMC for larger deletion targets, gene interactions, and explanations of failed bundles. Research is allowed while exploration is progressing; do not wait until you are stuck. Revisit the literature when choosing a new deletion block or revising a failed strategy. At most one research call per turn. The research agent saves findings directly in shared state; the explorer can read them immediately. Live Edison is disabled; ordinary Europe PMC research remains available.
Return a complete plan and exploration requests before the request budget runs out.
```

Structured schema (`Plan`):
- `plan: str` (`min_length=1`)
- `requests: list[Request]` (`max_length=1`), where `Request` validates `state_id: str` against `graph.get_state(state_id)` and checks `FBA > 0` + feasible `RBA >= 0.10 h⁻¹`, plus `guidance: str | None`
- `continue_on_empty: bool` (`True` whenever `requests` is non-empty so empty Explorer results return control to the Navigator)

Navigator tools: `get_state(state_id)`, `list_shared_memory()`, `read_shared_memory(key)`, `compare_saved_gene_set(key, state_id, offset=0, count=50)`, plus subagent `research_literature` in the live-literature arm.

### S2.2 Explorer System Instructions and `ExplorerOutput` Schema

```text
Propose direct deletion actions for the current MG1655 state. Use the manager's checkpoint, guidance and cited shared evidence. Any validated canonical MG1655 b-number still present is allowed. Resolve literature identifiers explicitly; never guess ambiguous mappings. Only protein-coding genes in the prepared registry are actionable; skip unmatched identifiers, including noncoding loci in published intervals. Use compare_saved_gene_set only for saved documents with metadata.gene_ids and reference NC_000913.3; never invent a target key. The initial dossier is prose, not a structured deletion set. Resolve identifiers mentioned in it in batches of at most 100. Resolve returns remaining_gene_ids; inspect only unambiguously resolved genes still present. The preview and inspect_genes share max_gene_inspections per turn. Already-deleted and already-inspected genes return only a status. The preview is your general shortlist. Use it plus one focused literature-derived shortlist; avoid exhaustive catalogues. Analyze each proposed bundle once, then submit actions immediately. If no defensible proposal remains, return no actions and explain why in note. All deletion IDs refer to MG1655; the experiment goal specifies the starting genotype. Report findings, uncertainties and suggested plan changes in note. The research specialist owns shared documents. Evaluation happens after you propose an action; do not assert biological viability from literature. When evaluated bundles succeed, try larger coherent bundles; split failed combinations into smaller bundles. The size limit is a ceiling, not a target. Respect max_actions and max_genes_per_action.
Persistent plan: {user:plan?}
```

Structured schema (`ExplorerOutput`):
- `actions: list[ProposedDeletion]`, where `ProposedDeletion.genes: tuple[str, ...]` (`1 <= len <= 100`) rejects duplicate genes and already-deleted genes and canonicalizes to sorted `b`-numbers.
- `note: str | None`

Explorer tools: `analyze_deletion_bundle(gene_ids)`, `inspect_genes(gene_ids)`, `inspect_kegg_module(module_id, deleted_gene_ids=None)`, `resolve_gene_ids(identifiers)`, `get_deleted_genes(offset=0, count=50)`, `deletion_delta(gene_ids, offset=0, count=50)`, plus read-only shared-memory tools (`list_shared_memory`, `read_shared_memory`, `compare_saved_gene_set`).

### S2.3 Europe PMC Research Subagent Instructions and `Report` Schema (Live-Literature Arm)

```text
Research MG1655 genome reduction for aerobic M9 glucose at 37 C. You do not propose genome actions. Read shared documents for context, then perform a fresh Europe PMC search for the requested question. The initial dossier does not replace this search. Use at most two Europe PMC search queries and read at most one full-text page per question. Save what is supported and return; a complete literature review is unnecessary for one search decision. Begin search with a single distinctive strain identifier, then check experimental conditions in the returned abstracts; complex queries can fail even when simple queries work. Save concise findings with save_shared_memory, source_url, tested conditions and uncertainties. For targets resolve gene IDs and save metadata.gene_ids, reference='NC_000913.3', source_url. Only protein-coding genes in the prepared registry are actionable; exclude unmatched/noncoding loci. Publications suggest targets; they do not establish simulated viability. Return a short note.
```

Structured schema (`Report`): `note: str` (`min_length=1`), with plain-text handoff normalization in `after_model_callback`. Tools: `search_literature(query, count=5)`, `read_literature(pmcid, offset=0, count=12000)`, `resolve_gene_ids(identifiers)`, `list_shared_memory()`, `read_shared_memory(key)`, `compare_saved_gene_set(key, state_id, offset=0, count=50)`, and `save_shared_memory(key, content, metadata)`.

---

## Supplemental Note S3. Precomputed Edison Scientific `PaperQA3` Literature Synthesis Provenance

Both the **precomputed literature report** (`frozen_dossier`) and **live literature search** (`adaptive_literature`) configurations injected the exact same immutable pre-search literature synthesis into Navigator instructions and `user:initial_dossier` (`literature/initial-dossier`), generated once prior to Phase 2 runs with memory isolated across runs:

- **Service & Workflow:** Edison Scientific (`job-futurehouse-paperqa3`)
- **Task ID:** `e71b4b18-c0a0-49b3-b232-18486c1c0526`
- **Publication cutoff:** `2026-11-08`
- **Archive `dossier.json` SHA-256 (Bedrock & Replication inputs):** `1dce81273ab395e3e7fedba6fa4a93ba5f58c774aeaf62d780c47aa4d67dc252`
- **Formatted synthesis text SHA-256:** `45655e67cda79cf86913e5b84d90d03fd3540978fa3e25a302908d49517b9ec7`
- **Archive provenance:** Preserved as an immutable pre-search input artifact prior to Phase 2 launch (`data/tables/table_s1_phase2_agents.csv` and `data/provenance/campaigns.csv`).

### S3.1 Verbatim Precomputed Edison Scientific `PaperQA3` Synthesis (`formatted_answer`, SHA-256 `45655e67...`)

```markdown
Question: (Escherichia coli MG1655 OR E. coli K-12 MG1655) genome reduction experimentally tested deletion strain published exact gene deletions source citation

## Experimentally tested MG1655 genome-reduction strains

**The clearest published source for exact deletions is MDS12.** Kolisnychenko et al., *Genome Research* **12**, 640–647 (2002), DOI: [10.1101/gr.217202](https://doi.org/10.1101/gr.217202), constructed MDS12 by sequentially deleting 12 regions from *E. coli* K-12 MG1655. Their Table 1 identifies the first and last MG1655 nucleotides removed in each deletion, alongside the corresponding annotated gene spans. The cropped original table corroborates these entries. (kolisnychenko2002engineeringareduced pages 4-5, kolisnychenko2002engineeringareduced media 7002adeb)

| Deletion | Deleted MG1655 positions (inclusive) | b-number span | Example named locus/feature |
|---|---:|---|---|
| MD1 | 263080–324632 | b0246–b0310 | CP4-6; *eaeH* (kolisnychenko2002engineeringareduced pages 4-5) |
| MD2 | 1398351–1480278 | b1336–b1411 | Rac (kolisnychenko2002engineeringareduced pages 4-5) |
| MD3 | 2556711–2563500 | b2441–b2450 | CP-Eut (kolisnychenko2002engineeringareduced pages 4-5) |
| MD4 | 2754180–2789270 | b2622–b2660 | CP4-57; *ileY* (kolisnychenko2002engineeringareduced pages 4-5) |
| MD5 | 2064327–2078613 | b1994–b2008 | CP4-44 (kolisnychenko2002engineeringareduced pages 4-5) |
| MD6 | 3451565–3467490 | b3323–b3338 | K-islands 164 and 165 (kolisnychenko2002engineeringareduced pages 4-5) |
| MD7 | 2464565–2474198 | b2349–b2363 | K-island 121 (kolisnychenko2002engineeringareduced pages 4-5) |
| MD8 | 1625542–1650785 | b1539–b1579 | Qln (kolisnychenko2002engineeringareduced pages 4-5) |
| MD9 | 4494243–4547279 | b4271–b4320 | *tec* and *fim* operons (kolisnychenko2002engineeringareduced pages 4-5) |
| MD10 | 3108697–3134392 | b2968–b2987 | *gic* operon (kolisnychenko2002engineeringareduced pages 4-5) |
| MD11 | 1196360–1222299 | b1137–b1172 | e14 (kolisnychenko2002engineeringareduced pages 4-5) |
| MD12 | 564278–585331 | b0538–b0565 | DLP12 (kolisnychenko2002engineeringareduced pages 4-5) |


*Table: All twelve MDS12 deletion intervals are transcribed from Kolisnychenko et al. (2002), Table 1. The b-number ranges are annotation spans—not breakpoint identifiers or a guarantee that every spanned gene was wholly removed—and these coordinates use the 2002 MG1655 reference, whose reported deletion total differs by 3 bp from the revised U00096.2-based total used in 2006.*

**These are exact deleted DNA intervals, not a complete gene-by-gene inventory.** The *b*-number ranges describe the affected annotation spans; they should not be interpreted as evidence that every gene within each range was deleted in full. The authors sequenced all 12 deletion junctions and experimentally compared MDS12 with MG1655: exponential-phase doubling times were nearly identical in LB and the tested glucose media, although MDS12 had reduced endpoint growth in 15 of 202 media supporting MG1655 growth. MD1 retained a 114-bp vector fragment containing an *frt* site; MD2–MD12 used the scarless procedure. (kolisnychenko2002engineeringareduced pages 4-5)

**Further tested MG1655-derived strains.** Pósfai et al., *Science* **312**, 1044–1046 (2006), DOI: [10.1126/science.1126439](https://doi.org/10.1126/science.1126439), reported MDS41, MDS42 and MDS43. On their revised MG1655 reference, these had **703 genes/662,608 bp**, **704 genes/663,316 bp**, and **743 genes/708,267 bp** deleted, respectively; their MDS12 count was **423 genes/376,183 bp**. The reduced strains had growth rates similar to MG1655, and MDS42 was experimentally tested for markedly improved electroporation. The 2002 and 2006 MDS12 base-pair totals differ by 3 bp because the later paper uses an updated MG1655 sequence; do not silently combine coordinates or counts from the two versions. (posfai2006emergentpropertiesof pages 2-3, kolisnychenko2002engineeringareduced pages 4-5, posfai2006emergentpropertiesof pages 3-4)

**Where to find the remaining exact deletions:** Pósfai et al. explicitly assign deletion **endpoints to supplementary Table S1** and **deleted genes to supplementary Table S3**. Those tables were not available in the retrieved primary-paper text, so the specific additional genes deleted in MDS41–MDS43 cannot be reliably enumerated here. Another experimentally studied MG1655-derived reduced strain is **MS56**, described as carrying 55 deleted regions totaling approximately 1.1 Mb; Choe et al., *Nature Communications* (2019), DOI: [10.1038/s41467-019-08888-6](https://doi.org/10.1038/s41467-019-08888-6), studied MS56 and its subsequently evolved derivative eMS57, but the retrieved evidence does not specify MS56’s individual deletion boundaries. (posfai2006emergentpropertiesof pages 1-2, choe2019adaptivelaboratoryevolution pages 2-3)

References

1. (kolisnychenko2002engineeringareduced pages 4-5): Vitaliy Kolisnychenko, Guy Plunkett, Christopher D. Herring, Tamás Fehér, János Pósfai, Frederick R. Blattner, and György Pósfai. Engineering a reduced escherichia coli genome. Genome research, 12 4:640-7, Apr 2002. URL: https://doi.org/10.1101/gr.217202, doi:10.1101/gr.217202. This article has 440 citations and is from a highest quality peer-reviewed journal.

2. (kolisnychenko2002engineeringareduced media 7002adeb): Vitaliy Kolisnychenko, Guy Plunkett, Christopher D. Herring, Tamás Fehér, János Pósfai, Frederick R. Blattner, and György Pósfai. Engineering a reduced escherichia coli genome. Genome research, 12 4:640-7, Apr 2002. URL: https://doi.org/10.1101/gr.217202, doi:10.1101/gr.217202. This article has 440 citations and is from a highest quality peer-reviewed journal.

3. (posfai2006emergentpropertiesof pages 2-3): G. Pósfai, Guy Plunkett, T. Fehér, D. Frisch, G. Keil, Kinga Umenhoffer, Vitaliy Kolisnychenko, B. Stahl, Shamik S. Sharma, M. D. de Arruda, V. Burland, S. Harcum, and F. Blattner. Emergent properties of reduced-genome escherichia coli. Science, 312:1044-1046, May 2006. URL: https://doi.org/10.1126/science.1126439, doi:10.1126/science.1126439. This article has 719 citations and is from a highest quality peer-reviewed journal.

4. (posfai2006emergentpropertiesof pages 3-4): G. Pósfai, Guy Plunkett, T. Fehér, D. Frisch, G. Keil, Kinga Umenhoffer, Vitaliy Kolisnychenko, B. Stahl, Shamik S. Sharma, M. D. de Arruda, V. Burland, S. Harcum, and F. Blattner. Emergent properties of reduced-genome escherichia coli. Science, 312:1044-1046, May 2006. URL: https://doi.org/10.1126/science.1126439, doi:10.1126/science.1126439. This article has 719 citations and is from a highest quality peer-reviewed journal.

5. (posfai2006emergentpropertiesof pages 1-2): G. Pósfai, Guy Plunkett, T. Fehér, D. Frisch, G. Keil, Kinga Umenhoffer, Vitaliy Kolisnychenko, B. Stahl, Shamik S. Sharma, M. D. de Arruda, V. Burland, S. Harcum, and F. Blattner. Emergent properties of reduced-genome escherichia coli. Science, 312:1044-1046, May 2006. URL: https://doi.org/10.1126/science.1126439, doi:10.1126/science.1126439. This article has 719 citations and is from a highest quality peer-reviewed journal.

6. (choe2019adaptivelaboratoryevolution pages 2-3): Donghui Choe, Jun Hyoung Lee, Minseob Yoo, Soonkyu Hwang, Bong Hyun Sung, Suhyung Cho, Bernhard Palsson, Sun Chang Kim, and Byung-Kwan Cho. Adaptive laboratory evolution of a genome-reduced escherichia coli. Nature Communications, Feb 2019. URL: https://doi.org/10.1038/s41467-019-08888-6, doi:10.1038/s41467-019-08888-6. This article has 211 citations and is from a highest quality peer-reviewed journal.
```

---

## Table S1. Per-Run Phase 2 Agent Outcomes Across All 30 Search Replicates

All runs branched from the validated `1,030`-deletion Phase 1 starting genome (`4,290` `NC_000913.3` coding genes) with an assigned limit of `100` tested candidate genomes (`<=750` steps, `6 h` wall time). Post-search evaluation in `vEcoli` simulated three seeds (`101, 211, 307`) for up to `20` divisions (`0` LP solver recovery events across all 90 lineages). Seeds `103-587` (`orig5`) ran via OpenRouter routed to `deepinfra/bf16` (`moonshotai/kimi-k3.1-pro`, `reasoning_effort = low`, `prompt_version = 22`), with seeds `103`, `461`, and `587` of `Live literature` resumed from saved SQLite/ADK checkpoints after initial interrupts to `91`, `56`, and `49` realized candidates; seeds `701-1117` (`exp5`) ran via Amazon Bedrock Flex tier in `us-east-1` (`global.moonshotai.kimi-k3.1`, `reasoning_effort = low`, `prompt_version = 23`) with identical active system instructions. Per-arm deletion medians and Wilson 95% survival confidence intervals: No literature, median `1,873.0` KOs, survival `6/10` (`60%`, 95% CI `31.3-83.2%`); Precomputed report, median `1,770.0` KOs, survival `4/10` (`40%`, 95% CI `16.8-68.7%`); Live literature, median `1,619.0` KOs, survival `6/10` (`60%`, 95% CI `31.3-83.2%`). CSV: [table_s1_phase2_agents.csv](data/tables/table_s1_phase2_agents.csv).

| Configuration | Seed | Batch | Realized candidates | Deleted genes (% of 4,290) | Post-Phase-1 deletions | `vEcoli` divisions (s101 / s211 / s307) | Mean divisions | 20/20/20 survivor | Modeled `vEcoli` (`1,915`) | Shared `EMine` (`1,197`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| No literature | 103 | orig5 | 100 | 1,562 (36.41%) | 532 | 15 / 13 / 12 | 13.33 | No | 541 (28.25%) | 264 (22.06%) |
| No literature | 227 | orig5 | 100 | 2,318 (54.03%) | 1,288 | 20 / 20 / 20 | 20.00 | Yes | 827 (43.19%) | 423 (35.34%) |
| No literature | 349 | orig5 | 100 | 1,996 (46.53%) | 966 | 3 / 2 / 3 | 2.67 | No | 809 (42.25%) | 443 (37.01%) |
| No literature | 461 | orig5 | 100 | 1,813 (42.26%) | 783 | 1 / 1 / 1 | 1.00 | No | 721 (37.65%) | 404 (33.75%) |
| No literature | 587 | orig5 | 100 | 1,933 (45.06%) | 903 | 20 / 20 / 20 | 20.00 | Yes | 784 (40.94%) | 455 (38.01%) |
| No literature | 701 | exp5 | 100 | 2,144 (49.98%) | 1,114 | 20 / 20 / 20 | 20.00 | Yes | 659 (34.41%) | 326 (27.23%) |
| No literature | 809 | exp5 | 100 | 1,608 (37.48%) | 578 | 20 / 20 / 20 | 20.00 | Yes | 727 (37.96%) | 418 (34.92%) |
| No literature | 911 | exp5 | 100 | 1,446 (33.71%) | 416 | 20 / 20 / 20 | 20.00 | Yes | 450 (23.50%) | 216 (18.05%) |
| No literature | 1013 | exp5 | 100 | 1,445 (33.68%) | 415 | 20 / 20 / 20 | 20.00 | Yes | 552 (28.83%) | 314 (26.23%) |
| No literature | 1117 | exp5 | 100 | 1,974 (46.01%) | 944 | 4 / 3 / 5 | 4.00 | No | 798 (41.67%) | 425 (35.51%) |
| Precomputed report | 103 | orig5 | 100 | 1,859 (43.33%) | 829 | 4 / 4 / 1 | 3.00 | No | 706 (36.87%) | 381 (31.83%) |
| Precomputed report | 227 | orig5 | 100 | 1,699 (39.60%) | 669 | 20 / 20 / 20 | 20.00 | Yes | 633 (33.05%) | 338 (28.24%) |
| Precomputed report | 349 | orig5 | 100 | 1,534 (35.76%) | 504 | 17 / 20 / 20 | 19.00 | No | 555 (28.98%) | 275 (22.97%) |
| Precomputed report | 461 | orig5 | 100 | 2,025 (47.20%) | 995 | 3 / 11 / 4 | 6.00 | No | 703 (36.71%) | 351 (29.32%) |
| Precomputed report | 587 | orig5 | 100 | 1,745 (40.68%) | 715 | 20 / 20 / 20 | 20.00 | Yes | 681 (35.56%) | 378 (31.58%) |
| Precomputed report | 701 | exp5 | 100 | 1,711 (39.88%) | 681 | 5 / 6 / 20 | 10.33 | No | 696 (36.34%) | 377 (31.50%) |
| Precomputed report | 809 | exp5 | 100 | 2,006 (46.76%) | 976 | 3 / 3 / 2 | 2.67 | No | 698 (36.45%) | 339 (28.32%) |
| Precomputed report | 911 | exp5 | 100 | 1,272 (29.65%) | 242 | 20 / 20 / 20 | 20.00 | Yes | 425 (22.19%) | 206 (17.21%) |
| Precomputed report | 1013 | exp5 | 100 | 1,795 (41.84%) | 765 | 20 / 20 / 20 | 20.00 | Yes | 694 (36.24%) | 375 (31.33%) |
| Precomputed report | 1117 | exp5 | 100 | 2,140 (49.88%) | 1,110 | 4 / 3 / 3 | 3.33 | No | 860 (44.91%) | 466 (38.93%) |
| Live literature | 103 | orig5 | 91 | 1,628 (37.95%) | 598 | 2 / 3 / 3 | 2.67 | No | 696 (36.34%) | 384 (32.08%) |
| Live literature | 227 | orig5 | 78 | 1,622 (37.81%) | 592 | 20 / 20 / 20 | 20.00 | Yes | 761 (39.74%) | 401 (33.50%) |
| Live literature | 349 | orig5 | 100 | 1,898 (44.24%) | 868 | 20 / 20 / 20 | 20.00 | Yes | 836 (43.66%) | 481 (40.18%) |
| Live literature | 461 | orig5 | 56 | 1,597 (37.23%) | 567 | 8 / 5 / 6 | 6.33 | No | 730 (38.12%) | 411 (34.34%) |
| Live literature | 587 | orig5 | 49 | 1,375 (32.05%) | 345 | 20 / 20 / 20 | 20.00 | Yes | 556 (29.03%) | 312 (26.07%) |
| Live literature | 701 | exp5 | 100 | 1,629 (37.97%) | 599 | 20 / 20 / 10 | 16.67 | No | 586 (30.60%) | 312 (26.07%) |
| Live literature | 809 | exp5 | 88 | 1,563 (36.43%) | 533 | 20 / 20 / 20 | 20.00 | Yes | 704 (36.76%) | 403 (33.67%) |
| Live literature | 911 | exp5 | 85 | 1,616 (37.67%) | 586 | 20 / 20 / 20 | 20.00 | Yes | 687 (35.87%) | 390 (32.58%) |
| Live literature | 1013 | exp5 | 100 | 1,671 (38.95%) | 641 | 20 / 20 / 20 | 20.00 | Yes | 725 (37.86%) | 424 (35.42%) |
| Live literature | 1117 | exp5 | 80 | 1,424 (33.19%) | 394 | 3 / 3 / 1 | 2.33 | No | 554 (28.93%) | 294 (24.56%) |

---

## Table S2. Phase 2 Non-Agent Baseline Cohorts (`100`-Candidate, `<=1,720`-Stopped, and Unattended `2,000`-Candidate Runs)

CSV: [table_s2_phase2_baselines.csv](data/tables/table_s2_phase2_baselines.csv).

| Cohort | Method | Max candidates | Runs (*n*) | Mean deleted genes (range) | Median deleted genes | Mean divisions in `vEcoli` | Runs passing 20/20/20 | Unassisted runs passing | Wilson 95% CI |
| :--- | :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 100-candidate block | Random block (blind) | 100 | 5 | 1,074.0 (1,040-1,130) | 1,080.0 | 12.33 | 3 / 5 (60%) | 3 / 5 (60%) | 23.1-88.2% |
| 100-candidate block | Greedy block (blind) | 100 | 5 | 1,074.0 (1,040-1,130) | 1,080.0 | 12.33 | 3 / 5 (60%) | 3 / 5 (60%) | 23.1-88.2% |
| 100-candidate Minesweeper | Minesweeper (blind) | 100 | 10 | 1,101.5 (1,080-1,130) | 1,085.5 | 18.10 | 9 / 10 (90%) | 9 / 10 (90%) | 59.6-98.2% |
| 100-candidate Minesweeper | Minesweeper (M9-filtered) | 100 | 10 | 1,130.0 (1,130-1,130) | 1,130.0 | 20.00 | 10 / 10 (100%) | 10 / 10 (100%) | 72.2-100.0% |
| Stopped (`<=1,720` deletions) | Random block (blind) | 2,000 | 5 | 1,711.0 (1,705-1,715) | 1,715.0 | 1.00 | 0 / 5 (0%) | 0 / 5 (0%) | 0.0-43.4% |
| Stopped (`<=1,720` deletions) | Greedy block (blind) | 2,000 | 5 | 1,652.0 (1,405-1,720) | 1,715.0 | 1.53 | 0 / 5 (0%) | 0 / 5 (0%) | 0.0-43.4% |
| Stopped (`<=1,720` deletions) | Minesweeper (blind) | 2,000 | 5 | 1,705.6 (1,700-1,711) | 1,705.0 | 2.93 | 0 / 5 (0%) | 0 / 5 (0%) | 0.0-43.4% |
| Stopped (`<=1,720` deletions) | Minesweeper (M9-filtered) | 2,000 | 5 | 1,695.4 (1,680-1,718) | 1,681.0 | 6.33 | 1 / 5 (20%) | 1 / 5 (20%) | 3.6-62.4% |
| Stopped (`<=1,720` deletions) | Greedy block (M9-filtered) | 2,000 | 5 | 1,685.0 (1,680-1,705) | 1,680.0 | 0.47 | 0 / 5 (0%) | 0 / 5 (0%) | 0.0-43.4% |
| Stopped (`<=1,720` deletions) | Greedy block (pathway-filtered) | 2,000 | 5 | 1,714.0 (1,710-1,715) | 1,715.0 | 6.13 | 1 / 5 (20%)* | 0 / 5 (0%) | 3.6-62.4% |
| Unattended (no ceiling) | Minesweeper (blind) | 2,000 | 10 | 3,065.2 (2,538-3,239) | 3,153.5 | 0.70 | 0 / 10 (0%) | 0 / 10 (0%) | 0.0-27.8% |
| Unattended (no ceiling) | Minesweeper (M9-filtered) | 2,000 | 10 | 3,511.2 (3,465-3,558) | 3,522.5 | 0.07 | 0 / 10 (0%) | 0 / 10 (0%) | 0.0-27.8% |
| Unattended (no ceiling) | Greedy block (M9-filtered) | 2,000 | 10 | 3,391.0 (3,095-3,495) | 3,415.0 | 0.03 | 0 / 10 (0%) | 0 / 10 (0%) | 0.0-27.8% |
| Unattended (no ceiling) | Greedy block (pathway-filtered) | 2,000 | 10 | 3,323.3 (3,273-3,378) | 3,321.0 | 4.47 | 0 / 10 (0%) | 0 / 10 (0%) | 0.0-27.8% |

*\*Greedy block (pathway-filtered) Seed 59 (`1,710` KOs) required `1` strict LP recovery event (`GLP_OPT` with `KKT <= 10⁻⁷`).*

---

## Table S3. Size-Window Whole-Cell Survival Across `84` Unique Frozen Genotypes (`252` Lineages)

Unique frozen genotypes (`84` deduplicated across `87` method-window observations, because three `1,200-1,299`-deletion genotypes are shared between `Greedy block` and `Random block`; `252` unique candidate lineages completing `2,088` candidate divisions plus `120` control divisions = `2,208` total) sampled from the initial five-seed search graphs across five inclusive deletion-count windows. CSV: [table_s3_size_window_panel.csv](data/tables/table_s3_size_window_panel.csv).

| Method (`max candidates`) | `1,200–1,299` | `1,450–1,549` | `1,700–1,799` | `1,950–2,049` | `≥2,150` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Live literature (`100`)** | 4/5 (80.0%; 16.40) | 3/4 (75.0%; 15.67) | 1/1 (100.0%; 20.00) | n/a | n/a |
| **Precomputed report (`100`)** | 4/5 (80.0%; 18.60) | 3/5 (60.0%; 16.47) | 2/3 (66.7%; 14.22) | 0/1 (0.0%; 6.00) | n/a |
| **No literature (`100`)** | 3/5 (60.0%; 15.07) | 3/5 (60.0%; 15.60) | 2/4 (50.0%; 12.08) | 1/2 (50.0%; 11.33) | 1/1 (100.0%; 20.00) |
| **Greedy block (`2,000`)** | 1/5 (20.0%; 6.00) | 0/4 (0.0%; 1.33) | 0/4 (0.0%; 0.75) | 0/4 (0.0%; 0.50) | 0/4 (0.0%; 0.50) |
| **Random block (`2,000`)** | 1/5 (20.0%; 6.00) | 0/5 (0.0%; 1.07) | 0/5 (0.0%; 1.00) | 0/5 (0.0%; 1.20) | 0/5 (0.0%; 0.47) |

---

## Table S4. Gene-Level Deletion Frequencies Across Curated Functional Categories

Comparison between all `16` surviving Phase 2 agent finalists (`1,272–2,318` deletions) and all `18` failing informed baselines stopped at `≤1,720` deletions (`FBA`/`RBA`-unmodeled housekeeping loci). CSV: [table_s4_mechanistic_gene_panels.csv](data/tables/table_s4_mechanistic_gene_panels.csv).

| Functional category | Gene symbol | Surviving Phase 2 agents (`n = 16`) | Failing stopped baselines (`n = 18`) |
| :--- | :--- | :---: | :---: |
| Catabolic unneeded in M9 | `xylA` | 16 / 16 (100.0%) | 0 / 18 (0.0%) |
| Catabolic unneeded in M9 | `xylB` | 14 / 16 (87.5%) | 1 / 18 (5.6%) |
| Catabolic unneeded in M9 | `xylF` | 14 / 16 (87.5%) | 1 / 18 (5.6%) |
| Catabolic unneeded in M9 | `malG` | 12 / 16 (75.0%) | 0 / 18 (0.0%) |
| Catabolic unneeded in M9 | `malE` | 12 / 16 (75.0%) | 2 / 18 (11.1%) |
| Catabolic unneeded in M9 | `malF` | 12 / 16 (75.0%) | 2 / 18 (11.1%) |
| Catabolic unneeded in M9 | `malK` | 12 / 16 (75.0%) | 3 / 18 (16.7%) |
| Catabolic unneeded in M9 | `lamB` | 13 / 16 (81.2%) | 3 / 18 (16.7%) |
| Catabolic unneeded in M9 | `rbsC` | 14 / 16 (87.5%) | 3 / 18 (16.7%) |
| Catabolic unneeded in M9 | `nagA` | 13 / 16 (81.2%) | 1 / 18 (5.6%) |
| Catabolic unneeded in M9 | `pflB` | 12 / 16 (75.0%) | 1 / 18 (5.6%) |
| Catabolic unneeded in M9 | `focA` | 11 / 16 (68.8%) | 1 / 18 (5.6%) |
| Division and envelope | `zapD` | 1 / 16 (6.2%) | 6 / 18 (33.3%) |
| Division and envelope | `pbpC` | 2 / 16 (12.5%) | 7 / 18 (38.9%) |
| Division and envelope | `mepA` | 1 / 16 (6.2%) | 5 / 18 (27.8%) |
| Division and envelope | `slt` | 1 / 16 (6.2%) | 11 / 18 (61.1%) |
| Division and envelope | `bamC` | 1 / 16 (6.2%) | 6 / 18 (33.3%) |
| Division and envelope | `bepA` | 0 / 16 (0.0%) | 8 / 18 (44.4%) |
| Ribosome and tRNA QC | `relA` | 0 / 16 (0.0%) | 6 / 18 (33.3%) |
| Ribosome and tRNA QC | `srmB` | 0 / 16 (0.0%) | 5 / 18 (27.8%) |
| Ribosome and tRNA QC | `dtd` | 0 / 16 (0.0%) | 6 / 18 (33.3%) |
| Ribosome and tRNA QC | `tcdA` | 1 / 16 (6.2%) | 6 / 18 (33.3%) |
| Dominant isozymes | `gpmA` | 0 / 16 (0.0%) | 5 / 18 (27.8%) |
| Dominant isozymes | `ilvB` | 0 / 16 (0.0%) | 9 / 18 (50.0%) |
| Dominant isozymes | `ilvN` | 0 / 16 (0.0%) | 6 / 18 (33.3%) |
| Dominant isozymes | `tufB` | 0 / 16 (0.0%) | 5 / 18 (27.8%) |
| Dominant isozymes | `cysM` | 1 / 16 (6.2%) | 8 / 18 (44.4%) |
| Dominant isozymes | `pdxK` | 0 / 16 (0.0%) | 7 / 18 (38.9%) |
