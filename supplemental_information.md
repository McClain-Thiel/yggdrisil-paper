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
