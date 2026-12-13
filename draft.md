<!--
Local working draft for the Yggdrisil genome-reduction paper (*Cell Systems* Research Article format).
Includes Main Manuscript, inline Figures 1-6, and Supplemental Information (Notes S1-S3 and Tables S1-S5) in one file for review.
Add inline notes anywhere as [NOTE: your note] or HTML comments (no dollar signs).
Status:
  - Front matter (Title, Highlights, In brief, Summary), Introduction, Results Subsections 1-5 + Table 1, Discussion, Limitations of the study, Resource availability, Declarations, Figures 1-6 (inline + legends), STAR Methods, References 1-34, and Supplemental Information (Notes S1-S3, Tables S1-S5): complete and verified against the N = 30 repaired dataset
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

*E. coli* is a common target for this work because it is ubiquitous in wet-lab biology and well characterized. Strains such as MDS42, with about 14% of the K-12 genome removed [2], and MS56, with about 23% removed [3], were built by painstakingly deleting regions carefully chosen by experts, one round of removals at a time. More recently, computational approaches have been used to design reduced genomes that stay viable in silico. Minesweeper and the Guess/Add/Mate Algorithm (GAMA) are two such hand-designed algorithms. Minesweeper is a staged divide-and-conquer search, and GAMA is a biased genetic algorithm. Both propose sets of gene knockouts, run a whole-cell model simulation, and check whether the simulated cell still divides [4]. Both were developed on the *Mycoplasma genitalium* whole-cell model [4], and Minesweeper was later adapted to *E. coli*, where an ML-based proxy model of the whole-cell simulations cut computational time by about 95% and helped reach the in silico `EMine-737` genome with roughly 40% of the modeled genes removed [5]. A variational autoencoder has also been proposed as a generative version of this approach, producing genomes that were screened in an *E. coli* whole-cell model and realized as sequences roughly 40% smaller than MG1655 [6]. However, these methods are primarily heuristic or statistical approaches, leaving substantial room to incorporate biological reasoning, functional annotations, and the scientific literature directly into the design process.

Ideally, we would like to bring biological background knowledge and reasoning into a system that iteratively deletes genes and tracks cell lineages, similar to how genome reduction is carried out experimentally. This lends itself well to tree- and graph-based state search, one of the oldest classes of algorithms in artificial intelligence [7]. State search involves defining a state of the world and the transitions that lead from one state to the next, then exploring states repeatedly until finding a viable solution or an optimum, as in breadth-first, depth-first, and heuristic A* search [7, 8]. More recently, large language model (LLM) agents have been combined with state search such that agents take on roles traditionally handled by deterministic algorithms, such as proposing actions and deciding which nodes to expand. In Tree of Thoughts and Language Agent Tree Search (LATS), a language model proposes and scores candidate steps inside a conventional tree search [9, 10]. Other systems allow agents to drive node expansion directly, such as The AI Scientist-v2, where an experiment-manager agent runs a best-first search and decides which nodes to expand [11].

These agentic search methods were primarily designed for verifiable domains such as mathematical reasoning, web navigation, and code generation, which are characterized by concrete, fast, and relatively noiseless rewards [10]. Biological design tasks present a different set of challenges. Wet-lab experiments are slow, costly, and noisy, which remains a major barrier to closed-loop experimental design [12]. Computational surrogates trade biological fidelity for speed and therefore rarely capture the accurate dynamics of a living cell [13]. Even when agents are applied to single-gene or few-gene perturbation design [14], deep genome reduction adds severe combinatorial path dependence: because redundant pathways and gene interactions link distant loci, early deletions constrain which remaining genes can still be removed later without killing the cell.

Here we introduce Yggdrisil, an open-source framework that uses LLM-powered agents with a persistent state graph for deep *E. coli* genome reduction. Rather than following a fixed heuristic, a coordinator agent navigates a branching tree structure of candidate genomes while an explorer agent inspects common bioinformatics tools and metabolic models to propose targeted gene deletions. Every tested state remains recorded and accessible, allowing agents to backtrack or explore alternative paths. We use the Vivarium port of whole-cell *E. coli* (vEcoli) to validate the stability of our proposed genomes, running the simulation for up to 20 generations, and benchmark three agent configurations against greedy and Minesweeper baselines. Across these benchmarks, agent-guided search substantially outperforms both baselines and produces stable genomes reduced by up to 54.0% of *E. coli* coding genes and up to 43.7% of modeled whole-cell genes, matching or exceeding prior whole-cell reduced-genome designs without running whole-cell simulations during search.

## Results

### Overview of Yggdrisil and the genome-reduction setup

In Yggdrisil, a search runs on a persistent directed acyclic graph consisting of three primitives: states, transitions between states (edges), and a search policy such as an agent (Figure 1A). For *E. coli* genome reduction, each state is a binary presence-absence array across the 4,290 protein-coding genes of *E. coli* K-12 MG1655 [15], and each node transition deletes 1 to 100 of the remaining genes. Node identity depends only on which genes are present or deleted; therefore, identical genomes reached in different orders merge onto the same node, and failed candidates remain in the graph as negative feedback. Yggdrisil uses a two-agent design built on Google's Agent Development Kit (ADK) [16], where one agent is responsible for trajectory planning and the other is responsible for local genome design. At each step, the Navigator Agent chooses which node to expand next, reviewing previous nodes and backtracking to earlier ancestors when necessary. Given that parent state, the Explorer Agent proposes a transition to a child node by choosing which of the remaining genes to remove. Yggdrisil then applies those deletions to create the new child state in the graph.

During search, the agents rely on fast local bioinformatics tools and metabolic models to estimate whether a candidate genome is viable, while we reserve longer-running *E. coli* whole-cell simulations for more robust post-search validation (Figure 1B). Evaluating a single candidate lineage for 20 generations in `vEcoli` [17] can take several hours and is prohibitively slow to run inside a search loop. To guide its proposals, the Explorer Agent has access to local tools covering gene identifiers and RefSeq functional descriptions [15], single-gene transposon-sequencing (Tn-seq) essentiality calls in LB and M9 media [18], `iML1515` metabolic network membership and gene-reaction rules [19], Kyoto Encyclopedia of Genes and Genomes (KEGG) orthology groups and 112 pathway modules (including whether proposed deletions break a module) [20, 21], and cumulative deletion counts and differences between states. Whenever a new candidate genome is committed to the graph, Yggdrisil automatically computes and adds five attributes to the state of that node: deleted and remaining coding gene counts, steady-state growth rate in flux balance analysis (FBA) on `iML1515` via `COBRApy` (1,513 mapped genes) [19, 22], proteome and ribosome feasibility in resource balance analysis (RBA) via `RBApy` and `RBAtools` at a `0.10 h⁻¹` growth floor (1,441 mapped genes) [2, 3, 23], deleted-gene counts by Tn-seq essentiality class [18], and intact KEGG pathway module count [20, 21].

Only states with positive `FBA` growth and feasible `RBA` allocation can be expanded further, preventing searches from building additional deletions onto infeasible states. A search terminates either when an agent decides a state should be terminal by proposing no transitions to new states, or when the system hits a budget limit (number of candidate genomes, steps, active wall time, or token and inference usage; Notes S1 and S2). Once a search terminates, we take its deepest candidate genome passing both `FBA` and `RBA` and evaluate it separately in our default `vEcoli` setup (unsupplemented aerobic M9 minimal glucose across three replicate seeds for up to 20 generations).

We split the experiments into two phases so that our main comparisons focused on high-risk deletions rather than easy, low-risk ones (Figure 1B). In Phase 1, we ran a single search configuration from an existing reduced strain to clear out safe deletions and find a deeper candidate genome that remained stable right up to the point where further cuts begin to risk division failure. Specifically, we started from `MS56` [3], a wet-lab reduced `MG1655` derivative with 20.8% of protein-coding genes removed (893 of 4,290 genes). We chose `MS56` because it was stable in our default `vEcoli` evaluation, unlike deeper reduced strains such as `D41c` [24], which arrested after a single division. Running the Yggdrisil agent with only these local bioinformatics tools from `MS56` gave a 97.3% pass rate across three 50-candidate runs (146 of 150 candidates passing `FBA` and `RBA`), and the deepest trajectory removed 137 additional genes to reach 1,030 total deletions (24.0% of coding genes, with 99 of 112 KEGG modules intact). This 1,030-deletion genome reached 20 generations across three separate trials, matching wild-type `MG1655` and establishing a stable starting point for Phase 2 exploration, where deletions carry a much higher risk of failure.

### Deep genome reductions with Yggdrisil agents

In Phase 2, we compared three Yggdrisil agent configurations, all using `Kimi K3.1 Pro` for the Navigator and the Explorer (Figure 2A; Table 1). In the **no literature** configuration, the agent was given only local bioinformatics tools designed to provide fast feedback during search, with no literature report or external search. In the **precomputed literature** configuration, we prompted the Edison Scientific literature search agent (PaperQA3; Note S3) once before the runs to generate a background report bringing the agent up to date on minimal and reduced *E. coli* genomes, and placed that report in the Navigator's prompt and shared memory. The report is a high-level summary of published work on *E. coli* genome reduction, including dispensable chromosomal regions, condition-specific pathways, and known synthetic-lethal gene dependencies. In the **live literature** configuration, the agent received the local bioinformatics tools, the precomputed Edison report, and a dedicated research subagent able to query and read full-text papers from Europe PMC during the run.

When studying genome minimization, reductions are generally only valid if the resulting cell survives and continues to reproduce, creating a trade-off between deletion depth and multi-generation stability in `vEcoli` evaluation (Figure 2B; Table 1). Running `vEcoli` for 20 generations tests long-term stability by checking whether a cell can synthesize what it needs to keep dividing, rather than living off the initial protein pool seeded by its ancestors for a few generations and then dying (an initial pool that is diluted more than a million-fold across 20 binary divisions) [5, 17]. Tracking completed divisions also separates highly stable genomes that reach all 20 generations from genomes that divide for several generations before dying out, such as cells that make some of a needed product but not enough, and from genomes that fail within the first one or two divisions.

We ran 10 independent Yggdrisil searches for each agent configuration, totaling 30 finalists (Figure 2; Table 1; Table S1). Of these 30 finalists, 16 completed all 20 divisions across all three `vEcoli` replicates (53.3%; Wilson 95% confidence interval, 36.1% to 69.8%). Agents with no literature cut deepest on average (1,823.9 mean deletions, with 6 of 10 runs completing 20 divisions), producing two surviving genomes with roughly half or more of all K-12 coding genes removed (54.0% and 50.0%; Figure 2B). Agents given precomputed literature reached a similar average depth (1,778.6 mean deletions, 4 of 10 completing 20 divisions), whereas agents with live literature stopped at shallower cuts on average (1,602.3 mean deletions, 6 of 10 completing 20 divisions). Overall division counts and 20-division survival did not differ significantly across the three configurations (Figure 2; Table 1; Table S1).

The deepest 20-division agent designs surpass both wet-lab reduced *E. coli* strains and prior state-of-the-art computational designs while using zero whole-cell simulations during search or training [5, 6]. Across all 4,290 K-12 coding genes, our deepest survivors removed 54.0%, 50.0%, 45.1%, and 44.2% of coding genes, exceeding minimal-medium laboratory strains such as `MS56` at 20.8% [3] and `DGF-298` at roughly 35.6% of chromosome length [25], as well as pangenome variational autoencoder designs at roughly 40% [6]. Within the 1,915 coding genes actively modeled in `vEcoli`, these survivors removed up to 43.7% of modeled genes, compared with 39.5% of the 1,219 genes modeled in the earlier whole-cell model for the in silico design `EMine-737` [5] and 24% to 37% for the viable VAE designs [6], which retained 63% to 76% of the genes in a model of 1,872 genes (Figure 5B). These whole-cell model versions and validation lengths differ (`EMine-737` was validated for six to ten generations, the VAE designs and ours for 20), so these comparisons are approximate.

### Benchmarking against existing methods

We benchmarked LLM-powered Yggdrisil search against the same search framework powered by two non-agent baseline approaches: naive block deletion and Minesweeper [4, 5]. We define block deletion as removing a pseudo-random selection of between 1 and 100 remaining genes in a single step. We use multi-gene blocks because single-gene deletion across a 4,290-gene search space is prohibitively slow compared with the up to 100 genes per node that Yggdrisil agents can delete. Block baselines start with 100-gene blocks and anneal through smaller sizes (50, 25, 10, 5, and 1 gene) whenever the previous block fails `FBA` or `RBA`. We either test one block per step in random block search or test up to eight blocks and promote the deepest passing state in greedy block search. We also implemented Minesweeper, which runs a divide-and-conquer search that tests large gene segments first, recursively splits failing segments into smaller subsegments, and combines viable cuts [4, 5].

To test the baselines as fairly as possible, we added compute, better biological tools, and higher deletion caps at each stage to see whether, under ideal conditions, they could match agent performance. Baseline proposals are still gated by `FBA` and `RBA` before a node can be expanded. Simple methods that do not look at gene identity therefore rarely remove large blocks of genes at once, because large deletions often fail these checks. In practice, both search families tend to fall back to small reductions of 10, 5, or 1 gene, and when any of those pass the `FBA` and `RBA` gates, that node is expanded and the process repeats. With the same 100-candidate budget used by the agents, blind block and Minesweeper searches made little headway, adding only 10 to 100 deletions beyond the starting genome (Table S2). To give these methods a fairer comparison, we increased their budget 20-fold to 2,000 candidate states.

Even with 2,000 candidates, non-agent baselines failed when left to run with no cap on total deletions. Alongside blind Minesweeper, we tested stronger versions of greedy block search and Minesweeper that manually protected M9-essential genes [18] or preserved all starting KEGG pathways. Across 40 uncapped 2,000-candidate runs, these four baselines averaged roughly 3,300 gene deletions (3,065 to 3,511 per method) while still passing `FBA` and `RBA`, yet none of the 40 runs reached the 20-division survival benchmark in `vEcoli`, averaging only 0.03 to 4.5 divisions (Figure 3A; Table 1; Table S2). Passing `FBA` and `RBA` is necessary but not sufficient for survival in more comprehensive in silico tests like `vEcoli`, because `FBA` and `RBA` model far fewer genes and focus mainly on metabolism. Unlike fixed heuristics, which keep deleting unmodeled genes whenever these checks pass, LLM-based agents can draw on broader gene annotations to work around this incomplete coverage.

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

Giving agents access to external literature increases token consumption on both reads and writes, which creates a budgeting concern because all agent runs are compared under identical token budgets. Live literature agents recorded between 40 and 76 Europe PMC searches per trace. They hit the token budget more often and searched 82.7 nodes on average, compared with 100 nodes for the no literature and precomputed literature runs (Table 1; Table S1). Live literature agents also made slightly fewer deletions per transition (7.0 vs. 7.5 and 7.9 on average), suggesting that the literature may make agents more cautious. The traces support this: in several cases the agent explicitly held back after searches failed to return supplementary K-12 deletion tables or surfaced stress-phenotype caveats. For example, in seed 461:

> *"No exact additional deletion regions, synthetic lethalities, or M9-specific growth defects were verified from accessible primary text in this pass; annotation-only candidate lists would be inference and are intentionally not promoted as experimentally deleted sets."*

Both the budget limits and the added caution slightly confound comparisons between agent runs. A live literature genome could be more stable because its genes were chosen better, or simply because the agent made fewer, shallower cuts. To separate these explanations, we compared genomes at matched deletion depths. We sampled intermediate and finalist genomes from the five initial search seeds of each agent configuration and the two block baselines across five deletion-size windows, yielding 84 unique genomes (Figure 4; Table S3). Up to 1,799 deletions, the three agent configurations showed similar division counts and 20-division survival rates (Figure 4; Table S3). Beyond roughly 1,800 deletions, `vEcoli` stability declined even for agent designs, and the 2,318-deletion no-literature design was the only survivor above 2,150 deletions. The blind block baselines failed almost immediately beyond 1,299 deletions (Figure 4; Table S3).

Together, these results suggest that live literature search does not substantially improve viability at a fixed deletion depth for a well-studied organism like *E. coli* K-12 MG1655, because the knowledge already available from pretraining and local tools (RefSeq, KEGG, and Tn-seq tables) is sufficient. Surfacing literature instead tends to remind the model to be cautious, making it less likely to commit to drastic changes. We suspect live literature search may be more valuable in less well-studied organisms, where an agent could use multi-hop reasoning to compare pathways from well-studied organisms in the literature to the one it is working on, rather than relying on information already synthesized during pretraining.

### Systems biology of the reduced genomes

To understand how agents use background knowledge about *E. coli* to design genomes, and why their surviving designs were often more reduced and more stable than the baselines, we took a systems biology approach and audited gene-deletion diversity, pathway specialization, and growth trajectories (Figures 5 and 6; Table S4).

First, the deleted genes were very diverse. Across the 16 surviving Phase 2 agents, 80.3% of all MG1655 coding genes (3,443 of 4,290) were deleted in at least one 20-division survivor, rising to 84.6% across all 64 study-wide survivors. Most genes beyond Phase 1 were deleted by only a few survivors, and only 847 were retained in every design (Figure 5A). Even our two deepest reductions took different routes: the live literature 1,898-deletion survivor and the no literature 2,318-deletion survivor deleted nearly the same number of genes modeled in `vEcoli` (836 vs. 827), and the deeper design simply removed more genes that `vEcoli` does not model.

We also tested whether agents exploited weaknesses in the evaluation by preferentially deleting genes that `vEcoli` does not model. We compared the share of deleted genes inside and outside each model's gene set among the 3,260 genes remaining after Phase 1. The surviving agents deleted 23.0% of genes modeled by `iML1515`, 20.1% of genes modeled by neither model, and only 14.7% of genes modeled by `vEcoli` but not `iML1515`. The `vEcoli`-only share was lower than the 17.6% deleted by size-stopped baselines. Agents were never told that finalists would be evaluated in `vEcoli`, and the search tools never exposed which genes it models, so test-time reward hacking is unlikely and these numbers show no sign of it.

Instead, we noticed that agents tended to remove groups of genes and operons specialized for environments and stressors absent from our aerobic M9 glucose condition. MG1655 carries many such systems, including pathways for other sugars (xylose, maltose, ribose, fucose), anaerobic respiration and hydrogenases, fimbriae and curli, and restriction and CRISPR defenses. Among the genes remaining after Phase 1, surviving agents removed roughly two thirds of the non-glucose sugar operons (64.3%) and anaerobic respiration genes (68.0%), compared with 23% and 31% in the size-stopped baselines (Figure 6A). The same designs left core machinery essentially intact: ribosomal proteins, tRNA synthetases, and ATP synthase were never deleted, and core division and envelope genes were deleted at 3% (Figure 6A). We tested this formally for each surviving design with a hypergeometric test of whether its deleted genes were enriched or depleted in each class relative to chance (Benjamini–Hochberg correction, 5% false discovery rate; Table S5). Anaerobic respiration genes were significantly enriched in 14 of 16 designs, and fimbriae, curli, and biofilm genes and non-glucose carbon operons in 13 of 16, at a median of 3.1 to 3.7 times the number expected by chance. Ribosomal proteins, amino-acid biosynthesis genes, and core division and envelope genes were significantly depleted in 15 of 16 designs. On a curated panel of 12 catabolic genes (Table S4), agents removed 80.7%, whereas pathway-filtered baselines, which had to keep all 99 starting KEGG modules intact, removed only 16.7%. Figure 6A shows the remaining classes.

Removing condition-specific systems is the biologically expected first step when streamlining a genome for a defined medium, and the agents arrived at it using only the gene annotations and tools they were given. The baselines, blocked from pruning these pathways, spent their cuts on unmodeled cell-division, envelope, quality-control, and isozyme genes, and on respiratory Complex I (`nuoA` to `nuoN`), which `iML1515` masks through the alternative dehydrogenase `ndh`. Blind and M9-filtered Minesweeper deleted 12.4 and 6.4 of the 13 Complex I subunits on average, compared with 1.1 in surviving agents (Table S4).

In addition to removing whole pathways, agents showed two other behaviors that neither FBA/RBA nor `vEcoli` can directly see. The first involves toxin-antitoxin (TA) pairs, in which a toxin gene is kept in check by a neighboring antitoxin gene. Deleting the antitoxin while keeping the toxin would leave the toxin unopposed in a living cell. Eight intact protein-coding TA pairs remained at the start of Phase 2, and none of them are modeled in `iML1515` (seven of eight are also absent from `vEcoli`). The agents handled them as pairs. In seed 103, for example, the Navigator instructed *"never delete an antitoxin while retaining its cognate active toxin; include a TA module only if both partners are present and clean"*, and the Explorer then removed five complete TA modules together while skipping incomplete remnants, noting that *"mazF, relBE, mqsR, rnlAB, and hicB were already deleted, preventing clean complete-pair additions, and singleton antitoxins were not deleted."* Across the surviving agents, 83.3% of TA events (55 of 66) deleted both genes together, compared with 31.3% (26 of 83) in size-stopped baselines (Fisher's exact p = 1.3 × 10⁻¹⁰; Figure 6B).

The second behavior is choosing between redundant pathways, known as pivot points: places where the minimal genome keeps one of two redundant pathways and removes the other [4]. A cell can survive with either branch or with both, but it needs at least one, so removing both is fatal. Our agents only ever removed one of the two (0 of 16 survivors removed both). Four survivors disrupted respiratory Complex I (`nuoA` to `nuoN`, one of them deleting all 13 subunits) while keeping the alternative NADH dehydrogenase `ndh`, and one survivor deleted `ndh` and kept Complex I. Likewise, five survivors deleted the transketolase `tktB` and one deleted `tktA`, never both (Figure 6C). The traces show agents reasoning about this choice explicitly. In one seed 461 live literature run, the Explorer considered *"NDH-I nuoA-N vs ndh, maybe delete nuo 13 genes, while ndh retained. Aerobic M9; model nonessential individually both. Big coherent modeled target."* (That particular run's finalist later arrested early, but the same choice appears among survivors.)

Finally, the whole-cell birth-mass trajectories explain why agents outperformed simple heuristics, and why steady-state FBA and RBA alone are not sufficient here. A `vEcoli` cell does not start from a blank slate. Generation 0 inherits the wild-type pools of proteins and RNA, even when genes have been deleted. These inherited molecules can carry a cell that lacks an essential gene through a few divisions, but each division dilutes them, so a design that is not truly viable eventually fails after a delay. A static metabolic check cannot see this delayed failure, but a multi-generation lineage can. In failing pathway-filtered greedy runs stopped at 1,720 deletions, cells coasted for 2 to 4 divisions and then arrested, with birth mass ballooning to a mean of 3.9-fold (up to 26.9-fold) its initial size as growth uncoupled from division. In contrast, all 48 lineages from the 16 surviving Phase 2 agents held a stable 1.00-fold birth mass through all 20 generations (Figure 6D).

## Discussion

We believe that LLMs, when structured by carefully designed harnesses and running inside purpose-built frameworks, can be very effective at biological design [12, 26, 27, 28]. Here we show that `Kimi K3.1 Pro` running inside the Yggdrisil framework designs deeply reduced *E. coli* genomes faster and more efficiently on a per-sample basis than handcrafted search algorithms and other algorithmic approaches [4, 5, 6]. Across our benchmarks, Yggdrisil produced stable genomes reduced by up to 54.0% of *E. coli* coding genes (and reduced by 43.7% across genes modeled by whole-cell *E. coli* in silico), matching or surpassing prior machine-learning and whole-cell designs [5, 6] where 2,000-candidate greedy and Minesweeper baselines repeatedly failed.

Framing deep genome reduction as a state search over a directed acyclic graph has several advantages. The effect of removing any single gene is hard to predict, but the graph lets an agent make a mistake that leaves the cell unviable, recover from it, and explore a similar but not identical path. At each node, Yggdrisil records the genome's gene presence/absence state alongside its `FBA` growth rate, `RBA` proteome feasibility, Tn-seq essentiality counts, and intact KEGG module count, and exposes the full graph of passing and failing states to the Explorer. This allows agents to traverse the graph and make informed choices about what to remove next. The graph also maintains lineages, as is done in the wet lab. If a researcher builds a deeply reduced strain that is not viable, they can walk back up the tree from that node toward a known stable ancestor until they reach a genome that is both sufficiently minimal and viable.

LLMs have shown remarkable strengths in the biological sciences and have been used to design antibodies and nanobodies, plan CRISPR experiments, and prioritize genetic perturbations [14, 26, 27, 28, 29]. Different approaches to biological design have complementary limits. Deterministic methods are cheap and can process far more data than an LLM because they are not constrained by token limits or context length, but they are rigid and brittle. Conversely, human scientists have excellent judgment but are limited by the number of studies and experimental results they can hold in mind at once and by the number of experiments they can run concurrently. LLM agents offer a compelling middle ground. They are far more flexible than traditional algorithms, and they can incorporate more data and run more concurrent experiments than a human. By combining planning and theoretical reasoning with the large amounts of data they can process at test time, agents bring some of the strengths of both humans and traditional algorithms to these tasks.

Our baseline methods, Minesweeper and greedy block search, illustrate this gap. Even within the same Yggdrisil framework they fail to match agents because, while they can process large amounts of data, they are not flexible enough to plan around an immediate short-term failure or to handle noisy signals. Our `FBA` and `RBA` tools model only about a third of *E. coli* coding genes (35.3% and 33.6%) and omit hundreds of genes that the whole-cell model includes, so passing them is necessary but not sufficient. Simple methods cannot draw on background knowledge and rely entirely on these tools, so even minimally reduced genomes can fail by deleting genes that `FBA` and `RBA` do not model or that cells need for other tasks.

Agents are very good at processing large amounts of text and are better than traditional algorithms at reasoning under uncertainty. They can make small jumps across annotations and pathways and have been shown to repurpose knowledge from similar domains. Yet they often struggle to make larger abductive leaps to genuinely new scientific principles [30] and to hold competing ideas in mind at once [31]. Our results reflect this. *E. coli* is one of the most studied organisms in biology, so most of its genes, gene functions, phenotypes, and prior genome-reduction results were likely already present in the pretraining data alongside the tools we provided. Giving agents additional literature at test time did not improve survival or how deeply they could cut, suggesting that pretrained knowledge paired with tools is sufficient for this task. The literature instead made agents more cautious: our deepest survivors (2,318, 2,144, and 1,933 deletions) all came from no literature runs. This may suggest that knowledge accumulated and synthesized during pretraining is more effective for specific biological agentic tasks than knowledge surfaced at inference time. We see literature retrieved at inference time making agents overly cautious, as reminders of conditional growth defects and synthetic-lethal risks accumulate in context. However, live literature search may still be valuable for less-studied organisms and other domains where little relevant knowledge is likely to be in pretraining.

Overall, our results show that structured harnesses around LLMs can yield strong results on biological design tasks. We believe this paradigm can extend to other areas of AI for science by combining the strengths of LLMs, such as breadth of knowledge, flexible reasoning, and speed, with those of human scientists, such as judgment, intuition, and experimental validation. Our next steps are to apply this approach to other domains and organisms, and ideally to build and test the designed genomes in the wet lab. Wet-lab validation will be costly and we cannot promise it, but it is the clearest path from computational hypotheses to verified minimal cells. Doing so, however, requires first acknowledging the limitations of both the method and this study.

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
- The genome-minimization application code (including the Minesweeper and block-deletion baselines), frozen protocols, and comparison summaries are available at `https://github.com/McClain-Thiel/yggdrisil-minimal-ecoli` (software under the PolyForm Noncommercial License 1.0.0; original text, figures, and data under CC BY-NC 4.0).
- The normalized data ledger, analysis notebooks, figure code, and manuscript verification script are available at `https://github.com/McClain-Thiel/yggdrisil-paper` (analysis code under the PolyForm Noncommercial License 1.0.0; original text, figures, and tables under CC BY-NC 4.0).
<!-- TODO before submission: deposit a tagged snapshot of both repositories, the data ledger, and the agent traces (agents.sqlite and graph.sqlite per run, about 20 GiB) in a DOI-issuing repository (for example Zenodo) and cite the DOI here. -->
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

**Figure 1. Yggdrisil state-graph framework and genome-reduction setup.**  
**(A)** Search loop. Each node of a persistent directed acyclic graph stores a gene presence/absence array over the 4,290 *E. coli* K-12 coding genes. The Navigator selects a viable node to expand (in the live literature configuration it can also dispatch a Europe PMC research subagent), the Explorer proposes deletions using local bioinformatics tools and shared literature notes, and the Runner caches fast checks (`FBA`, `RBA`, Tn-seq essentiality, KEGG module completeness) for each new child. Equivalent deletion sets merge onto one node, and failed candidates remain in the graph so the Navigator can backtrack.  
**(B)** Experimental design. In-loop search signals are separated from post-search whole-cell evaluation in `vEcoli` (three replicate seeds, up to 20 divisions, unsupplemented M9 glucose). Phase 1 advances the `MS56` strain from 893 to 1,030 coding deletions, and all Phase 2 agent and baseline runs start from that shared genome.

![Figure 2. Phase 2 genome reduction and whole-cell division stability across Yggdrisil agent configurations](figures/figure2_agents.png)

**Figure 2. Phase 2 genome reduction and division stability across agent configurations.**  
**(A)** Deleted coding genes and `vEcoli` completed divisions for each of the 30 Phase 2 agent runs (10 per configuration; Table S1).  
**(B)** Deletion depth versus mean completed divisions for all 30 runs, with published reduction benchmarks (`MS56` [3], `DGF-298` [25], and the roughly 40% genome-size reduction of VAE designs [6]) for reference.

![Figure 3. Benchmarking Yggdrisil agents against 2,000-candidate Minesweeper and greedy baselines](figures/figure3_benchmarks.png)

**Figure 3. Benchmarking Yggdrisil agents against Minesweeper and greedy block baselines.**  
**(A)** Baselines left to run 2,000 candidates without a deletion cap (10 runs each) removed 3,065 to 3,511 genes on average but completed few divisions in `vEcoli`. All of these runs passed the local `FBA` and `RBA` checks.  
**(B)** Phase 2 agents compared with baselines stopped at or below 1,720 deletions (Table S2), showing mean completed divisions and the number of runs that reached 20 divisions. `†`, one pathway-filtered greedy run required a linear-program solver recovery (0/5 unassisted).

![Figure 4. Size-matched comparison of literature search strategies and block baselines across deletion windows](figures/figure4_literature_windows.png)

**Figure 4. Size-matched comparison of literature strategies and block baselines.**  
Mean completed divisions in `vEcoli` **(A)** and fraction of genomes completing all 20 divisions **(B)** for 84 unique genomes sampled from the initial five-seed search graphs across five deletion-size windows, for the three agent configurations and the 2,000-candidate block baselines (Table S3).

![Figure 5. Diversity of deleted genes and comparison with prior in silico designs](figures/figure5_coverage.png)

**Figure 5. Diversity of deleted genes and comparison with prior in silico designs.**  
**(A)** Number of the 16 surviving Phase 2 designs that deleted each of the 3,260 genes retained after Phase 1. Across the 16 survivors, 3,443 of 4,290 genes (80.3%) were deleted at least once, and 3,630 (84.6%) across all 64 study-wide survivors.  
**(B)** Share removed by our deepest survivor (no literature, 2,318 deletions) and our deepest survivor in terms of `vEcoli`-modeled genes (live literature, 1,898 deletions), compared with prior in silico *E. coli* designs. Left, genome length removed (coding-gene base pairs relative to 4.64 Mb for ours; realized genome sizes for the six viable VAE designs [6], range 38.2% to 42.1%; the line marks the lower end). Right, share of the genes in each study's whole-cell model: 1,915 here, 1,219 for `EMine-737` (482 removed [5]), and 1,872 for the VAE designs [6] (range of the 100 sampled designs, 24% to 37% removed; line marks the lower end). The whole-cell models and validation lengths differ, so the comparisons are approximate.

![Figure 6. Systems biology of the surviving designs](figures/figure6_systems_biology.png)

**Figure 6. Systems biology of the surviving designs.**  
**(A)** For each surviving Phase 2 design, the number of genes deleted in each class relative to the number expected by chance (hypergeometric test, Benjamini–Hochberg correction, 5% false discovery rate; Table S5). Dots are individual designs (filled when significantly enriched or depleted), diamonds are medians, and right-hand columns count significant designs. Gene counts are in parentheses.  
**(B)** Outcomes whenever one of the eight intact toxin-antitoxin pairs was touched, in surviving designs (66 events) and size-stopped baselines (83 events; Fisher's exact p = 1.3 × 10⁻¹⁰).  
**(C)** For five redundant pathway pairs, which branch each surviving design removed. No design removed both branches of any pair.  
**(D)** Birth mass in the last generation relative to the first across `vEcoli` lineages. Dots are lineages and diamonds are means.

## STAR Methods

### Key resources table

| REAGENT or RESOURCE | SOURCE | IDENTIFIER |
| :--- | :--- | :--- |
| **Deposited data** | | |
| *Escherichia coli* K-12 substr. MG1655 reference genome | Blattner et al. [15] | RefSeq: NC_000913.3; Assembly: GCF_000005845.2 |
| *E. coli* K-12 LB and M9 Tn-seq essentiality calls | Choe et al. [18] | DOI: 10.1128/msystems.00896-22 (Table S1) |
| KEGG Orthology and pathway module definitions | Kanehisa and Goto [20]; Takami et al. [21] | `https://www.kegg.jp/kegg/` |
| *E. coli* genome-scale metabolic model *i*ML1515 | Monk et al. [19] | BiGG: iML1515 |
| *E. coli* K-12 wild-type RBA model | Bulović et al. [23] | RBA-models commit `973f00e0618493e6df6af52bdde55686168fda62` |
| Reduced genome MDS42 | Pósfai et al. [2] | GenBank: AP012306 |
| Reduced genome MS56 (deleted-locus table) | Park et al. [3] | Supplementary Table S3 of Park et al. [3] (1,005 deleted `b`-number locus tags) |
| Reduced genome DGF-298 (W3110 background; construction [25]) | Matteau et al. [33] | GenBank: CP127119.1; W3110 parent control AP009048.1 |
| Reduced genomes D33a, D37c16, and D41c | Kotaka et al. [24] | GenBank: AP027453.1 (D33a), AP027460.1 (D37c16), AP027461.1 (D41c) |
| Yggdrisil *E. coli* genome-reduction application, protocols, and evaluation summaries | This study | `https://github.com/McClain-Thiel/yggdrisil-minimal-ecoli` |
| Manuscript data ledger, analysis notebooks, and figure code | This study | `https://github.com/McClain-Thiel/yggdrisil-paper` |
| **Software and algorithms** | | |
| Yggdrisil persistent state-graph framework | This study; Russell and Norvig [7]; Hart et al. [8] | `https://github.com/McClain-Thiel/yggdrisil` (v0.1.0; commit `1c217cc8443d4fa73f0efe1b4d69c02c9b572e92`) |
| Google Agent Development Kit (ADK) | Google [16] | `https://github.com/google/adk-python` (PyPI: google-adk v2.13.0) |
| COBRApy | Ebrahim et al. [22] | PyPI: cobra v0.32.1 |
| LiteLLM (model routing to OpenRouter and Amazon Bedrock) | BerriAI | PyPI: litellm v1.106.4 |
| RBApy and RBAtools | Bulović et al. [23] | RBApy v3.0.3; RBAtools v2.0.1 |
| *E. coli* Whole-Cell Model (`vEcoli`) | Macklin et al. [17] | `https://github.com/CovertLab/vEcoli`, commit `b2078bd8e226c5d319bb9ddaa10a1f2f1fcfdbbc` with one patched solver file (`wholecell/utils/_netflow/nf_glpk.py`, SHA-256 `5ad8cd9ca727381032bb852b2b786465424598fbba1c261ac36741377db01686`) |
| Language model (`Kimi K3.1 Pro`) | Moonshot AI (via OpenRouter routed to DeepInfra `bf16`, and Amazon Bedrock) | Model IDs: `moonshotai/kimi-k3.1-pro`; `bedrock:global.moonshotai.kimi-k3.1` |
| Scientific literature synthesis service | Edison Scientific | PaperQA3 pre-search report (cutoff 2026-11-08) |
| Europe PMC REST API (live literature search and full-text retrieval) | Europe PMC | `https://europepmc.org/RestfulWebService` |
| `minimap2` (via `mappy` v2.30) | Python package `mappy` | PyPI: mappy v2.30 |

### Experimental model and study participant details

This study did not use human participants, animals, or physical bacterial strains. The experimental model is *in silico*: all computational experiments modeled the 4,290 canonical protein-coding genes (`b`-number locus tags) of *Escherichia coli* K-12 substr. MG1655 (RefSeq NC_000913.3, 4,641,652 bp) [15] under unsupplemented aerobic M9 minimal glucose conditions at 37 °C. Phase 1 started from the MS56 coding deletion set (893 deleted genes) [3] and produced a validated 1,030-deletion genome (retaining 99 of 112 wild-type KEGG modules) from which all Phase 2 comparative searches branched.

### Method details

#### Yggdrisil state-graph search framework

We built Yggdrisil as a lightweight, open-source Python framework, v0.1.0 for Python 3.11+, for agentic optimization over persistent state graphs, drawing on classic state-space search [7, 8]. Source code and documentation are available under the MIT License at `https://github.com/McClain-Thiel/yggdrisil` and `https://mcclain-thiel.github.io/yggdrisil/`. Yggdrisil is designed strictly as a domain-agnostic search substrate rather than a general agent framework or biology library: domain representations, simulators, and biological tools remain in user code, while Yggdrisil keeps domain states, feedback signals, and search decisions cleanly separated.

Users define a search problem by specifying an initial state, a deterministic transition function that applies an action to a state, and an identity key for each state. States hold only the candidate design itself, without prompts, transcripts, or scores. Because state identity depends only on the design, equivalent designs reached through different sequences of actions automatically merge into the same node in a persistent SQLite directed acyclic graph (DAG). Transitions between states are stored separately from the history of search attempts, and each proposed move is logged with its originating decision and outcome as created, reused, validation failure, or skipped at a candidate limit. Every valid candidate, including designs that fail in-loop checks, stays in the graph together with its cached signal results, allowing policies to diagnose dead ends and branch from earlier ancestors without repeating calculations.

Search policies receive a read-only view of the graph and current run status, and return proposed actions without modifying the graph directly. Because every policy uses this same interface, random baselines, heuristic algorithms, and AI agents can be compared on the exact same problem, feedback signals, and search graph. For agentic search, Yggdrisil splits search control into two roles. A **Navigator** inspects existing states, open branches, and notes left by earlier steps to choose which parent state to expand next, including revisiting earlier ancestors when a branch stalls. An **Explorer** then examines that parent state, its history, and its recorded signals, queries user-provided tools, and returns structured action proposals along with a short note summarizing what it tried and learned. Agent invocations run through Google Agent Development Kit (ADK) [16] with SQLite session persistence, schema-checked structured outputs, recoverable feedback on invalid tool arguments, and hard per-step and per-run limits on model requests, tool calls, and token usage, saving full reasoning and tool traces alongside each decision.

The runner drives the search loop from start to finish (Figure 1A). It initializes the starting state, computes its search-time feedback signals, asks the policy for proposals, validates and applies each action to update the graph, and caches signal outputs on newly reached states by state identity, signal name, version, and configuration hash so duplicate candidates are not recomputed. Search stops when a run hits user-defined limits on candidate states, steps, wall time, or inference budget, or when the policy returns no further proposals. Independent SQLite commits at each step boundary enable clean resumption after interruptions, reconciling pending events and backfilling incomplete states, and graphs can be inspected live via `yggdrisil inspect` or exported to JSON, GraphML, and NetworkX.

#### Phase 1 and Phase 2 genome-reduction formulation

We framed *E. coli* genome reduction as state-graph search over the 4,290 canonical protein-coding `b`-number locus tags of *E. coli* K-12 MG1655 [15]. Each state is the binary presence-absence array across those 4,290 coding genes, stored canonically as the immutable set of deleted `b`-numbers, making deletion order irrelevant, and each action removes 1 to 100 currently retained genes.

Removing well-characterized K-12 mobile elements, cryptic prophages, insertion sequences, and flagellar clusters is relatively forgiving, as shown by engineered strains such as MDS42, with about 14% removed [2], and MS56 [3]. We projected MS56 onto our 4,290-gene `NC_000913.3` coding registry by extracting the 1,005 deleted `b`-number locus tags reported in Supplementary Table S3 of Park et al. [3] and retaining the 893 canonical protein-coding `b`-numbers, or 20.8% of the registry, while excluding non-coding RNAs, pseudogenes, and retired locus tags. In Phase 1, starting from those 893 MS56 coding deletions, we ran a nine-run pilot of three agent configurations (no literature, a frozen literature dossier, and adaptive literature search; seeds 17, 29, and 43; 50 candidates per run). In the no-literature runs, 146 of 150 proposed candidates, or 97.3%, passed both `FBA` and `RBA`, and the deepest trajectory (seed 29) accepted 49 of 50 candidates and removed 137 additional coding genes to reach 1,030 total deletions (one adaptive-literature run also removed 137 genes), keeping 99 of 112 wild-type KEGG modules intact while already missing 53 genes called essential in both LB and M9 by Choe et al. [18]. Even past this point, 100-candidate Minesweeper runs advancing from 1,030 to 1,080 to 1,130 deletions completed 20 divisions in `vEcoli` in 19 of 20 runs. In Phase 2, we branched all comparative agent and baseline runs from this shared, validated 1,030-deletion Phase 1 genome so that search steps focused on deeper deletions where failures emerge. Both wild-type MG1655 and the 1,030-deletion Phase 1 genome completed 20 divisions across all control lineages in every `vEcoli` evaluation batch, and every Phase 2 method inherited the 1,030-deletion starting node without counting against its candidate limit.

#### Search-time feedback signals and RBA floor calibration

During search, each newly reached candidate genome returns five local feedback signals:

1. **Genome size:** Deleted and remaining coding genes out of the 4,290-gene registry.
2. **Flux balance analysis (FBA):** Steady-state growth on `iML1515` across 1,513 mapped genes out of 1,516 model genes and 2,712 reactions, including 651 pure-`OR` isozyme reactions [19], using `COBRApy` `v0.32.1` [22] under aerobic M9 minimal glucose, reporting solver status and predicted growth rate in `h⁻¹`.
3. **Resource balance analysis (RBA):** Proteome and cellular-machinery allocation using `RBApy` `v3.0.3` and `RBAtools` `v2.0.1` on the *E. coli* K-12 RBA model across 1,441 mapped genes and 8,378 constraints with a wild-type maximum of `0.599 h⁻¹` [23], testing feasibility at a `0.10 h⁻¹` growth floor.
4. **Experimental gene essentiality:** LB and M9 glucose Tn-seq calls and insertion indices (`ecIPKM`) from Choe et al. [18], categorized as `Essential`, `Conditionally essential`, `Nonessential`, `Ambiguous`, or `Unknown`.
5. **KEGG module completeness:** Boolean `AND`/`OR` completeness across 112 wild-type KEGG pathway modules, 99 of which start intact in the Phase 1 genome [20, 21].

All five signals are saved on every candidate node and shown directly to the agent, which decides where to explore next and which genes to remove. Across agents, block baselines, and Minesweeper, parent expansion is restricted to nodes with positive `FBA` growth above `0 h⁻¹` and feasible `RBA` at or above `0.10 h⁻¹` so searches do not build further cuts onto steady-state-infeasible states, while failed nodes remain visible in the graph so agents can inspect why they failed and backtrack. Before launching Phase 2 searches, we calibrated this `0.10 h⁻¹` RBA growth floor on two wet-lab reduced-genome controls, MDS42 [2] and MS56 [3], alongside an earlier FBA-only design: all three showed positive FBA growth, whereas adding the `0.10 h⁻¹` RBA requirement accepted both MDS42 and MS56 while rejecting the degenerate FBA-only genome. For sequenced reduced assemblies including MDS42, DGF-298 at 2,991,126 bp [33], noting the known `SK_gcald_c` glycolaldehyde sink discrepancy in `iML1515` [34], and rich-medium evolved strains D33a, D37c16, and D41c down to 2,600,243 bp [24], coding-gene deletion projections were derived by `minimap2` whole-genome alignment (`asm5` preset, mapping quality at least 20) against `NC_000913.3`, marking coding genes wholly contained within unaligned reference intervals of at least 1,000 bp; these strains were characterized in rich AM3 medium and carry evolved background mutations [24], and in our unsupplemented M9 `vEcoli` simulations D41c arrested after 1 division. When a search terminates, one finalist is frozen from its graph before whole-cell evaluation by selecting the candidate passing both FBA and RBA with the most deleted genes, breaking ties by FBA growth rate and ascending state hash.

#### Post-search whole-cell evaluation in vEcoli

After each search terminated, we evaluated the nominated genomes in `vEcoli` pinned at commit `b2078bd8e226c5d319bb9ddaa10a1f2f1fcfdbbc` [17], with a single patched solver file (`wholecell/utils/_netflow/nf_glpk.py`, SHA-256 `5ad8cd9ca727381032bb852b2b786465424598fbba1c261ac36741377db01686`) that logs and latches linear-program numerical recoveries, and which was never queried during search (Figure 1B). Simulations ran in unsupplemented aerobic M9 minimal glucose minus amino acids with `operons=False` and `single_daughters=True`. For every deleted coding gene, de novo transcription was disabled by zeroing `rna_synth_prob`, `rna_expression`, `exp_free`, `exp_ppgpp`, `basal_prob`, `attenuation`, and `delta_prob`, verified prior to simulation launch. Each nominated genotype was simulated across three independent replicate seeds, `101`, `211`, and `307`, for up to 20 generations with a `10,800 s` wall-time cap per cell cycle, requiring roughly 5 to 6 h of wall time per 20-generation lineage. We recorded completed divisions per lineage as a continuous stability measure alongside 20-generation survival across all three replicates, `reached_max_generations`, biological growth arrest, `nondivision_max_duration`, and numerical crashes, `model_exception`. Any linear-program numerical recovery steps (`GLP_OPT` with finite `KKT ≤ 10⁻⁷`) were latched and logged per cell; zero cells required recovery across all 30 Phase 2 agent finalists (90 candidate lineages), and one cell required recovery across the 1,720-deletion-capped baseline comparisons in `greedy_block_annotated_safe` seed 59.

#### Agent configurations, literature conditions, and non-agent baselines

In all Phase 2 agent runs, both the Navigator and the Explorer ran `Kimi K3.1 Pro` with low reasoning effort (`reasoning_effort = low`), `8,000` maximum output tokens, `open_set` width `active_width = 12` with `parents_per_step = 1`, `max_actions = 2`, up to `100` genes per action, `max_model_requests = 12`, `max_tool_calls = 8`, and `max_gene_inspections = 200`; this model was selected because it handled benign bacterial gene-deletion prompts without false-positive safety refusals. At each step, the Navigator maintained a persistent written plan, reviewed candidate genomes in the graph, and selected one viable parent state to expand; the Explorer then inspected gene annotations and pathway context using local bioinformatics tools (`resolve_gene_ids`, `inspect_genes`, `inspect_kegg_module`, `analyze_deletion_bundle`, `get_deleted_genes`, and `deletion_delta`) and proposed up to two deletion sets. Full Navigator, Explorer, and research-subagent system prompts, structured output and tool schemas (`prompt_version = 22` in `orig5` and `23` in `exp5` with identical active instructions), the verbatim frozen Edison report, and an annotated `StateNode` and step walkthrough are provided in Supplemental Information (Notes S1 to S3; Tables S1 to S5) and the application repository. Across Phase 2, we ran 10 independent search seeds per configuration (30 runs total) under per-run limits of 100 new candidate genomes, 750 steps, 6 h active wall time, and a per-run model spend cap of 30 US dollars (the limit reached by the live literature runs that stopped early); temperature and top_p were omitted from inference requests so both providers applied Kimi K3.1 Pro's native reasoning defaults (`temperature = 1.0`, `top_p = 0.95`), and the run seed controlled search ordering only (the seed was not sent to the model): five initial seeds (`103`, `227`, `349`, `461`, and `587`) ran via OpenRouter routed to `deepinfra/bf16` (`moonshotai/kimi-k3.1-pro`) and five expansion seeds (`701`, `809`, `911`, `1013`, and `1117`) ran via Amazon Bedrock Flex tier in `us-east-1` (`global.moonshotai.kimi-k3.1`). Deletion depth, `vEcoli` division counts, and 20-division survival did not differ between the OpenRouter/DeepInfra and Bedrock five-seed batches (1,773.6 vs. 1,696.3 mean deletions, Mann–Whitney *U* p = 0.46; 12.9 vs. 14.6 mean divisions, p = 0.51; 7/15 vs. 9/15 survival, Fisher's exact p = 0.72). The three configurations differed as follows:

1. **No literature:** The agent uses only the local bioinformatics tools querying gene symbols, names, and RefSeq product descriptions, Choe et al. Tn-seq essentiality calls and `ecIPKM` insertion indices, `iML1515` metabolic-model membership, and KEGG Orthology and pathway module definitions; all 10 runs reached 100 candidates.
2. **Precomputed literature:** The agent receives the same local bioinformatics tools plus an immutable cited literature synthesis generated once by Edison Scientific (`job-futurehouse-paperqa3`, cutoff November 8, 2026) summarizing published *E. coli* genome reductions, dispensable M9 glucose pathways, and synthetic-lethal gene pairs, provided in the Navigator prompt and shared session state with memory isolated across runs; all 10 runs reached 100 candidates.
3. **Live literature:** The agent receives the local bioinformatics tools and the precomputed Edison report, and the Navigator can also invoke an isolated research subagent (`search_literature` and `read_literature`) to query Europe PMC papers during the run. Seeds 349, 701, and 1013 reached the full 100-candidate limit; seeds 227, 809, 911, and 1117 stopped cleanly at their per-run token and inference usage limit at 78, 88, 85, and 80 candidates; and seeds 103, 461, and 587 in the initial OpenRouter/DeepInfra batch initially hit provider or validation interrupts at 49, 2, and 21 candidates and were resumed from their saved SQLite and ADK checkpoints along the same trajectories to 91, 56, and 49 candidates prior to final `vEcoli` validation (averaging 82.7 realized candidates across all 10 runs).

We compared these three agent configurations against six non-agent baselines run from the same 1,030-deletion Phase 1 genome under a 2,000-candidate limit (Figure 1B; Table 1). We used a 2,000-candidate limit because initial 100-candidate baseline runs added only 10 to 100 deletions beyond the 1,030-gene Phase 1 start, as unguided 50- to 100-gene blocks routinely hit FBA- or RBA-essential genes. The six baselines comprised: (i) blind **greedy block** with neighborhood width 8 and **random block** with width 1 testing seeded deletion blocks of sizes 100, 50, 25, 10, 5, and 1, alongside **blind Minesweeper**, our adaptation of staged chromosomal divide-and-conquer search [4, 5]; (ii) **M9-filtered greedy block** and **M9-filtered Minesweeper**, which restrict deletions to genes not called essential or conditionally essential in M9 glucose by Choe et al. [18]; and (iii) **pathway-filtered greedy block**, which combines M9 nonessentiality filtering with strict preservation of all 99 starting KEGG pathway modules. In our Minesweeper implementation (`MinesweeperPolicy`), remaining allowed coding genes are ordered by chromosomal start coordinate on `NC_000913.3` and partitioned into contiguous segments of up to 100 genes using a seed-determined first-segment offset of 1 to 100 genes. Stage 1 tests each segment individually from the 1,030-deletion starting genome at up to eight proposals per step and recursively bisects any `FBA`- or `RBA`-failing segment larger than 10 genes into left and right halves. Stage 2 sorts viable segments from largest to smallest and greedily accumulates compatible deletions along three parallel chains initialized from the three largest viable segments, after which Stage 3 devotes any remaining candidate budget to greedy block refinement across block sizes of 25, 10, 5, and 1 genes at width 8 from the deepest feasible genome.

#### Stopped-baseline and size-bucketed evaluation cohorts

To compare baselines and agents at matched genome sizes and separate deletion size from literature access without new model calls, we ran two additional `vEcoli` evaluation cohorts. First, we stopped the 2,000-candidate baseline trajectories at 1,720 or fewer total deletions, frozen prospectively as the floored mean of the initial 15 pre-repair Phase 2 agent finalists (1,720.4 deletions, compared with 1,734.9 across all 30 repaired finalists), yielding 1,405 to 1,720 deletions across five seeds per baseline. Second, we evaluated a retrospective panel of 84 unique frozen genotypes, spanning 252 candidate lineages plus 6 control lineages and 2,208 completed divisions, sampled across five deletion-size windows (1,200 to 1,299, 1,450 to 1,549, 1,700 to 1,799, 1,950 to 2,049, and 2,150 or more deletions) from the initial five-seed agent and 2,000-candidate block search graphs after deduplicating identical genotypes across arms.

### Quantification and statistical analysis

Statistical summaries treat independent search seeds (`n = 10` per Phase 2 agent configuration, `N = 30` pooled; `n = 10` per unattended baseline, `N = 40` pooled; and `n = 5` per stopped baseline, `N = 30` pooled across all six baselines and `N = 20` across the four Minesweeper and informed greedy baselines) as the unit of replication and the three `vEcoli` simulation seeds (`101`, `211`, `307`) as technical replicates of each genotype. For each arm, we report mean completed divisions across all replicate lineages, mean and SD (and median and range) of deleted coding genes, and the fraction of runs completing all 20 divisions across all three seeds alongside Wilson 95% confidence intervals. Group comparisons use two-sided Fisher's exact tests for 20-division survival, two-sided Mann–Whitney *U* tests for pairwise continuous comparisons, and Kruskal–Wallis tests across the three literature arms. Statistical power was evaluated at two-sided `α = 0.05` using exact unconditional Fisher's exact power and 50,000-trial Monte Carlo Mann–Whitney *U* simulations calibrated against exact rank-sum critical values. Expanding each agent configuration and its comparator from `n = 5` to `n = 10` increased arm-level Fisher power against `0%` unattended baselines at 60%–70% survival from 33.7%–52.8% to 83.4%–95.3% (36.7% at 40% survival; `≥80%` power for survival rates `≥58.1%`) and raised Mann–Whitney *U* power at standardized shift `d = 1.40` from 38.2% to 80.2% (`95.1%` at `d = 1.80`). Across the pooled 30-run agent cohort, exact Fisher power reaches >99.9% against unattended 2,000-candidate baselines (`N = 40`), 98.3% against all 30 stopped baselines, and 90.6% against the 20 Minesweeper and informed greedy stopped baselines, whereas binary survival contrasts between agent configurations at `n = 10` versus `n = 10` require a 59 to 68 percentage-point gap for 80% power when the lower arm's survival is 10% to 40% (58 points when it is 0%). Post-hoc gene-set comparisons across `vEcoli`-evaluated genomes audited unique dispensable coding loci across the 16 surviving Phase 2 agent finalists (3,443 unique genes removed) as well as all 201 evaluated genotypes including all 64 unassisted 20-division survivors (3,630 unique genes), functional-panel overlap against the 1,915-gene active `vEcoli` five-process set and the 1,197-gene Minesweeper panel [5], deletion frequencies across curated condition-specific catabolic operons, `FBA`/`RBA`-unmodeled cell-division and envelope factors, ribosome and tRNA quality-control genes, dominant isozymes, and Complex I (`nuoA` to `nuoN`) gene sets across all 16 surviving Phase 2 agent finalists versus the 18 failing informed baselines (Table S4), and per-lineage final-to-initial birth-mass ratios in `vEcoli`.

## References

1. Hutchison, C.A., III, et al. (2016). Design and synthesis of a minimal bacterial genome. *Science* 351, aad6253. https://doi.org/10.1126/science.aad6253
2. Pósfai, G., et al. (2006). Emergent properties of reduced-genome *Escherichia coli*. *Science* 312, 1044–1046. https://doi.org/10.1126/science.1126439
3. Park, M.K., Lee, S.H., Yang, K.S., Jung, S.-C., Lee, J.H., and Kim, S.C. (2014). Enhancing recombinant protein production with an *Escherichia coli* host strain lacking insertion sequences. *Appl. Microbiol. Biotechnol.* 98, 6701–6713. https://doi.org/10.1007/s00253-014-5739-y
4. Rees-Garbutt, J., Chalkley, O., Landon, S., Purcell, O., Marucci, L., and Grierson, C. (2020). Designing minimal genomes using whole-cell models. *Nat. Commun.* 11, 836. https://doi.org/10.1038/s41467-020-14545-0
5. Gherman, I.M., Sharma, K., Rees-Garbutt, J., Pang, W., Abdallah, Z.S., Gorochowski, T.E., Grierson, C.S., and Marucci, L. (2025). Accelerated design of *Escherichia coli* reduced genomes using a whole-cell model and machine learning. *Cell Syst.* 16, 101392. https://doi.org/10.1016/j.cels.2025.101392
6. Shcherbakova, A., Sharma, K., Thiel, M., Chen, Y., Grierson, C.S., Marucci, L., Buchan, D., and Barnes, C.P. (2024). Designing minimal *E. coli* genomes using variational autoencoders. *bioRxiv*. https://doi.org/10.1101/2024.10.22.619620
7. Russell, S., and Norvig, P. (2021). Artificial Intelligence: A Modern Approach, 4th edn (Pearson).
8. Hart, P.E., Nilsson, N.J., and Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE Trans. Syst. Sci. Cybern.* 4, 100–107. https://doi.org/10.1109/TSSC.1968.300136
9. Yao, S., et al. (2023). Tree of Thoughts: deliberate problem solving with large language models. *Adv. Neural Inf. Process. Syst.* 36, 11809–11822. https://doi.org/10.52202/075280-0517
10. Zhou, A., Yan, K., Shlapentokh-Rothman, M., Wang, H., and Wang, Y.-X. (2024). Language agent tree search unifies reasoning, acting, and planning in language models. *Proc. 41st Int. Conf. Mach. Learn. (ICML)*, PMLR 235, 62138–62160.
11. Yamada, Y., et al. (2025). The AI Scientist-v2: workshop-level automated scientific discovery via agentic tree search. *arXiv*, arXiv:2504.08066.
12. Qi, C., et al. (2026). Artificial intelligence agents for biological research: a survey. *Brief. Bioinform.* 27, bbag075. https://doi.org/10.1093/bib/bbag075
13. Duan, H., et al. (2025). Measuring scientific capabilities of language models with a systems biology dry lab. *Adv. Neural Inf. Process. Syst.* 38 (Datasets and Benchmarks Track), 123834–123902. https://doi.org/10.52202/085713-3733 (preprint: arXiv:2507.02083)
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
33. Matteau, D., Champie, A., Grenier, F., and Rodrigue, S. (2023). Complete sequence of the genome-reduced *Escherichia coli* DGF-298. *Microbiol. Resour. Announc.* 12, e00665-23. https://doi.org/10.1128/mra.00665-23
34. Champie, A., Lachance, J., Sastry, A., Matteau, D., Lloyd, C., Grenier, F., Lamoureux, C., Jeanneau, S., et al. (2024). Diagnosis and mitigation of the systemic impact of genome reduction in *Escherichia coli* DGF-298. *mBio* 15, e00873-24. https://doi.org/10.1128/mbio.00873-24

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
- **Table S5.** Hypergeometric Enrichment and Depletion of Functional Gene Classes Among Genes Deleted by the 16 Surviving Phase 2 Designs (Related to Figure 6A)

*Machine-readable CSV versions of Tables S1–S5 are provided in [`data/tables/`](data/tables/), with campaign-level S3/W&B provenance in [`data/provenance/campaigns.csv`](data/provenance/campaigns.csv) and documentation in [`data/README.md`](data/README.md).*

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

## Table S5. Hypergeometric Enrichment and Depletion of Functional Gene Classes Among Genes Deleted by the 16 Surviving Phase 2 Designs

Each surviving design was treated as a draw of `n` genes (those deleted beyond Phase 1) without replacement from the `N = 3,260` genes retained after Phase 1, of which `K` belong to the class and `k` were deleted. Following the per-sample hypergeometric framework of Shcherbakova et al. [6], enrichment is the upper-tail probability `P(X ≥ k) = 1 − HyperGeoCDF(k − 1, N, K, n)` and depletion is the lower-tail probability `P(X ≤ k)`. Benjamini–Hochberg correction was applied across the 13 classes separately for each design and tail, and results are summarized across designs by the median enrichment ratio (observed ÷ expected deleted genes) and the number of designs significant at a 5% false discovery rate. Classes are defined by gene-symbol patterns (or the RefSeq keyword "phage") listed in `analysis/paper_data.py` (`gene_classes`). Small classes have limited power to detect depletion. Per-design values are printed in `analysis/systems_biology.ipynb` (Section 6) and produced by `class_enrichment` in `analysis/paper_data.py`.

| Class | Type | Genes in class | Median observed ÷ expected | Designs enriched (of 16) | Designs depleted (of 16) |
| :--- | :--- | ---: | ---: | ---: | ---: |
| Anaerobic respiration & hydrogenases | Conditionally dispensable | 55 | 3.39 | 14 | 0 |
| Fimbriae, curli & biofilm | Conditionally dispensable | 28 | 3.69 | 13 | 0 |
| Non-glucose carbon operons | Conditionally dispensable | 75 | 3.12 | 13 | 0 |
| Restriction & CRISPR-Cas defense | Conditionally dispensable | 8 | 1.33 | 7 | 0 |
| Prophage-annotated genes | Conditionally dispensable | 11 | 1.57 | 3 | 0 |
| Core division & envelope | Core machinery | 65 | 0.10 | 0 | 15 |
| Ribosomal proteins | Core machinery | 54 | 0.00 | 0 | 15 |
| tRNA synthetases | Core machinery | 22 | 0.00 | 0 | 11 |
| ATP synthase | Core machinery | 8 | 0.00 | 0 | 1 |
| DNA replication | Core machinery | 14 | 0.00 | 0 | 4 |
| Amino-acid biosynthesis | Core machinery | 46 | 0.00 | 0 | 15 |
| Division/QC/isozyme panel | Core machinery | 16 | 0.00 | 0 | 4 |
| Complex I (nuoA-N) | Core machinery | 13 | 0.00 | 1 | 4 |
