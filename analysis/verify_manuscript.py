#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "numpy>=1.26",
#   "pandas>=2.2",
#   "scipy>=1.13",
# ]
# ///
"""Verify cryptographic data lineage, recompute manuscript statistics, check Cell Systems rules, and export Tables S1-S5.

Usage:
    python3 analysis/verify_manuscript.py
    uv run analysis/verify_manuscript.py --no-write-tables
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

import numpy as np
from scipy import stats

ANALYSIS_DIR = Path(__file__).resolve().parent
if str(ANALYSIS_DIR) not in sys.path:
    sys.path.insert(0, str(ANALYSIS_DIR))

from paper_data import (  # noqa: E402
    ARM_ORDER,
    INFORMED_STOPPED_METHODS,
    PaperDataset,
    fisher_unconditional_power,
    load_dataset,
    class_enrichment,
    mwu_mc_power,
    wilson_ci,
    write_supplemental_tables,
)

ROOT = ANALYSIS_DIR.parent
DEFAULT_DRAFT = ROOT / "draft.md"
DEFAULT_TABLES_DIR = ROOT / "data" / "tables"


def verify_stats(ds: PaperDataset) -> None:
    """Verify K-12 annotations, cryptographic genotype hashes, arm stats, hypothesis tests, and power."""
    assert len(ds.k12) == 4290
    assert len(ds.phase1_set) == 1030
    assert len(ds.iml_set) == 1513
    assert len(ds.vecoli_set) == 1915
    assert len(ds.emine_set) == 1197
    assert len(ds.nuo_set) == 13
    assert len(ds.campaigns) == 14
    assert len(ds.runs) == 132
    assert len(ds.genotypes) == 61
    assert len(ds.trajectories) == 186

    agents = ds.runs[ds.runs["cohort"] == "phase2_agent"]
    assert len(agents) == 30
    assert int(agents["solver_recoveries"].sum()) == 0

    expected_arms = {
        "no_literature": (1823.9, 300.4, 1873.0, 14.10, 6, (31.3, 83.2)),
        "precomputed_literature_report": (1778.6, 253.5, 1770.0, 12.43, 4, (16.8, 68.7)),
        "live_literature_search": (1602.3, 141.1, 1619.0, 14.80, 6, (31.3, 83.2)),
    }
    arm_dels: dict[str, np.ndarray] = {}
    arm_divs: dict[str, np.ndarray] = {}
    for arm_key, _ in ARM_ORDER:
        sub = agents[agents["method"] == arm_key]
        assert len(sub) == 10
        dels = sub["deleted_genes"].to_numpy(dtype=float)
        divs = sub["mean_divisions"].to_numpy(dtype=float)
        passed = int(sub["survived_20"].sum())
        arm_dels[arm_key] = dels
        arm_divs[arm_key] = divs

        e_mean, e_sd, e_med, e_div, e_pass, e_ci = expected_arms[arm_key]
        assert round(float(dels.mean()), 1) == e_mean
        assert round(float(dels.std(ddof=1)), 1) == e_sd
        assert float(np.median(dels)) == e_med
        assert round(float(divs.mean()), 2) == e_div
        assert passed == e_pass
        _, lo, hi = wilson_ci(passed, 10)
        assert (round(lo, 1), round(hi, 1)) == e_ci

    pool_dels = agents["deleted_genes"].to_numpy(dtype=float)
    pool_divs = agents["mean_divisions"].to_numpy(dtype=float)
    total_pass = int(agents["survived_20"].sum())
    assert total_pass == 16
    assert round(float(pool_dels.mean()), 1) == 1734.9
    _, lo_p, hi_p = wilson_ci(total_pass, 30)
    assert (round(lo_p, 1), round(hi_p, 1)) == (36.1, 69.8)

    # Provider batch parity (orig5 vs exp5)
    orig = agents[agents["batch"] == "orig5"]
    exp = agents[agents["batch"] == "exp5"]
    mwu_del = float(stats.mannwhitneyu(orig["deleted_genes"], exp["deleted_genes"], alternative="two-sided").pvalue)
    mwu_div = float(stats.mannwhitneyu(orig["mean_divisions"], exp["mean_divisions"], alternative="two-sided").pvalue)
    assert round(mwu_del, 3) == 0.455
    assert round(mwu_div, 3) == 0.514

    # Within-agent Kruskal-Wallis
    kw_del = stats.kruskal(*(arm_dels[k] for k, _ in ARM_ORDER))
    kw_div = stats.kruskal(*(arm_divs[k] for k, _ in ARM_ORDER))
    assert round(float(kw_del.pvalue), 4) == 0.1289
    assert round(float(kw_div.pvalue), 3) == 0.795

    # Baselines & exact Fisher / MWU p-values
    unatt = ds.runs[ds.runs["cohort"] == "unattended_no_ceiling"]
    stopped = ds.runs[ds.runs["cohort"] == "stopped_le_1720"]
    assert len(unatt) == 40 and int(unatt["survived_20"].sum()) == 0
    assert len(stopped) == 30 and int(stopped["survived_20"].sum()) == 2 and int(stopped["unassisted_survived_20"].sum()) == 1

    p_fish_unatt = float(stats.fisher_exact([[total_pass, 30 - total_pass], [0, 40]]).pvalue)
    p_mwu_unatt = float(stats.mannwhitneyu(pool_divs, unatt["mean_divisions"], alternative="two-sided").pvalue)
    p_fish_stop = float(stats.fisher_exact([[total_pass, 30 - total_pass], [2, 28]]).pvalue)
    p_mwu_stop = float(stats.mannwhitneyu(pool_divs, stopped["mean_divisions"], alternative="two-sided").pvalue)
    assert abs(p_fish_unatt - 5.86e-8) < 1e-9
    assert abs(p_mwu_unatt - 1.05e-11) < 1e-12
    assert abs(p_fish_stop - 1.45e-4) < 1e-5
    assert abs(p_mwu_stop - 1.89e-7) < 1e-8

    # Fisher unconditional & Monte Carlo MWU power checks
    assert round(fisher_unconditional_power(10, 10, 0.40, 0.0), 3) == 0.367
    assert round(fisher_unconditional_power(10, 10, 0.60, 0.0), 3) == 0.834
    assert round(fisher_unconditional_power(10, 10, 0.70, 0.0), 3) == 0.953
    assert fisher_unconditional_power(10, 10, 0.581, 0.0) >= 0.80 > fisher_unconditional_power(10, 10, 0.580, 0.0)
    assert round(fisher_unconditional_power(30, 30, 2 / 30, total_pass / 30), 3) == 0.983
    assert round(100.0 * fisher_unconditional_power(30, 20, total_pass / 30, 2 / 20), 1) == 90.6
    assert round(100.0 * mwu_mc_power(5, 5, 1.40), 1) == 38.2
    assert round(100.0 * mwu_mc_power(10, 10, 1.40), 1) == 80.2
    assert round(100.0 * mwu_mc_power(10, 10, 1.80), 1) == 95.1

    # Clean Phase 2 survivor union & mechanistic cohort counts
    surv_sets = [set(ds.genotypes[sid]["deleted_gene_ids"]) for sid in agents.loc[agents["survived_20"], "state_id"]]
    assert len(set().union(*surv_sets)) == 3443
    fail_18 = stopped[(~stopped["survived_20"]) & (stopped["method"].isin(INFORMED_STOPPED_METHODS))]
    assert len(fail_18) == 18

    # 3-compartment model-coverage audit across 3,260 post-Phase-1 remaining genes
    k12_idx = ds.k12.set_index("b_number")
    rem = k12_idx[~k12_idx["in_phase1_start_1030"]]
    c_iml = set(rem.index[rem["in_iml1515_1513"]])
    c_vec = set(rem.index[rem["in_vecoli_1915"] & (~rem["in_iml1515_1513"])])
    c_unm = set(rem.index[(~rem["in_vecoli_1915"]) & (~rem["in_iml1515_1513"])])
    assert len(c_iml) == 1229 and len(c_vec) == 440 and len(c_unm) == 1591
    ag_post = [s - ds.phase1_set for s in surv_sets]
    assert round(100.0 * float(np.mean([len(s & c_iml) / len(c_iml) for s in ag_post])), 1) == 23.0
    assert round(100.0 * float(np.mean([len(s & c_vec) / len(c_vec) for s in ag_post])), 1) == 14.7
    assert round(100.0 * float(np.mean([len(s & c_unm) / len(c_unm) for s in ag_post])), 1) == 20.1

    # 8 intact protein-coding TA pairs coupling check
    sym2b = {row["symbol"]: b for b, row in k12_idx.iterrows()}
    ta8 = [("dinJ", "yafQ"), ("yafN", "yafO"), ("hipB", "hipA"), ("yefM", "yoeB"), ("higA", "higB"), ("prlF", "yhaV"), ("ghoS", "ghoT"), ("chpS", "chpB")]
    ta_counts = {}
    for key, sids in [("ag", agents.loc[agents["survived_20"], "state_id"]), ("bs", stopped["state_id"])]:
        both = orph_a = orph_t = 0
        for sid in sids:
            dset = set(ds.genotypes[sid]["deleted_gene_ids"])
            for a, t in ta8:
                da, dt = (sym2b[a] in dset), (sym2b[t] in dset)
                if da and dt: both += 1
                elif da and not dt: orph_a += 1
                elif dt and not da: orph_t += 1
        ta_counts[key] = (both, orph_t, orph_a, both + orph_t + orph_a)
    assert ta_counts["ag"] == (55, 7, 4, 66)
    assert ta_counts["bs"] == (26, 32, 25, 83)
    p_ta = float(stats.fisher_exact([[55, 11], [26, 57]]).pvalue)
    assert abs(p_ta - 1.32e-10) < 1e-11

    # Subunit-exact pathway pivot-point checks across 16 surviving Phase 2 agents
    ndh_b = sym2b["ndh"]
    nuo_only = sum(bool(s & ds.nuo_set) and (ndh_b not in s) for s in surv_sets)
    nuo_all13 = sum(ds.nuo_set.issubset(s) and (ndh_b not in s) for s in surv_sets)
    ndh_only = sum((ndh_b in s) and not (s & ds.nuo_set) for s in surv_sets)
    both_resp = sum(bool(s & ds.nuo_set) and (ndh_b in s) for s in surv_sets)
    assert (nuo_only, nuo_all13, ndh_only, both_resp) == (4, 1, 1, 0)

    tkt_a, tkt_b = sym2b["tktA"], sym2b["tktB"]
    assert sum((tkt_a in s) and (tkt_b not in s) for s in surv_sets) == 1
    assert sum((tkt_b in s) and (tkt_a not in s) for s in surv_sets) == 5
    assert sum((tkt_a in s) and (tkt_b in s) for s in surv_sets) == 0

    # Environmental specialization vs. core division/envelope classes across post-Phase-1 genes
    stop_post = [set(ds.genotypes[sid]["deleted_gene_ids"]) - ds.phase1_set for sid in stopped["state_id"]]
    env_checks = [
        (r"^(nar[GHIJKLPQXL]|nap[ABCDFGH]|nir[BDC]|nrf[ABCDEFG]|dms[ABCD]|tor[ACDRSTYZ]|frd[ABCD]|hya[ABCDEF]|hyb[ABCDEFGO]|hyc[ABCDEFGH]|hyf[ABCDEFGHIJR]|fdn[GHI])$", 55, 68.0, 30.7),
        (r"^(fim[ACDFI]|csg[ABCDEFG]|yeh[ABCD]|yad[CKLMN]|ybg[DOPQ]|ycb[QRSTUVF]|yfc[OPQRSTUV]|yra[HIJK]|bcs[ABCEFGQRZ]|pga[ABCD]|wca[ABCDEF])$", 28, 68.1, 18.5),
        (r"^(lac[ZYA]|gal[ETKM]|ara[BADFGHJ]|xyl[ABFGHR]|mal[EFGKMPQSTZ]|lamB|rbs[ABCDKR]|fuc[AOPIKUR]|gat[ABCDYZR]|srl[ABDMER]|mtl[ADR]|man[XYZ]|uhp[ABCT]|glp[ABCDEKQT]|mel[ABR]|tre[BCFR]|uid[ABC]|ebg[ACR])$", 75, 64.3, 23.2),
        (r"^(hsd[RMS]|mcr[ABC]|mrr|cas[123ABCDE])$", 8, 46.9, 15.4),
        (r"^(fts[ABEHIKLNQWXYZ]|zipA|zap[ABCD]|min[CDE]|mrd[AB]|mre[BCD]|mur[ABCDEFGIJ]|lpx[ABCDHKLM]|bam[ABCDE]|lpt[ABCDEFG]|lol[ABCDE]|tol[ABQR]|pal)$", 65, 2.9, 10.1),
    ]
    for pat, n_expected, ag_pct, bs_pct in env_checks:
        gset = set(rem.index[rem["symbol"].str.match(pat, na=False)])
        assert len(gset) == n_expected
        assert round(100.0 * float(np.mean([len(s & gset) / len(gset) for s in ag_post])), 1) == ag_pct
        assert round(100.0 * float(np.mean([len(s & gset) / len(gset) for s in stop_post])), 1) == bs_pct

    # Core machinery never deleted by surviving designs; genes retained by all 16 survivors (Figure 5A, Figure 6A)
    core_patterns = [
        r"^(rpl[A-Z]|rps[A-Z]|rpm[A-Z])$",
        r"^(alaS|argS|asnS|aspS|cysS|glnS|gltX|glyQ|glyS|hisS|ileS|leuS|lysS|metG|pheS|pheT|proS|serS|thrS|trpS|tyrS|valS)$",
        r"^atp[A-H]$",
    ]
    for pat in core_patterns:
        gset = set(rem.index[rem["symbol"].str.match(pat, na=False)])
        assert gset and all(len(s_ & gset) == 0 for s_ in ag_post)
    union_post = set().union(*ag_post)
    assert len(set(rem.index) - union_post) == 847

    # Hypergeometric class enrichment across the 16 surviving designs (Table S5, Figure 6A)
    _, enr = class_enrichment(ds)
    by = enr.set_index("class")
    assert [int(by.loc[c, "designs_enriched"]) for c in ("Anaerobic respiration & hydrogenases", "Fimbriae, curli & biofilm", "Non-glucose carbon operons")] == [14, 13, 13]
    assert [int(by.loc[c, "designs_depleted"]) for c in ("Ribosomal proteins", "Amino-acid biosynthesis", "Core division & envelope")] == [15, 15, 15]
    assert 3.1 <= by.loc["Non-glucose carbon operons", "median_enrichment_ratio"] <= 3.2 and 3.6 <= by.loc["Fimbriae, curli & biofilm", "median_enrichment_ratio"] <= 3.7

    print(
        f"[OK] Stats & raw data verified: N={len(agents)} Phase 2 runs, {total_pass}/30 survivors, "
        f"provider equivalence p={mwu_del:.3f}/{mwu_div:.3f}, KW divisions p={float(kw_div.pvalue):.3f}"
    )


def verify_draft(draft_path: Path) -> None:
    raw = draft_path.read_text(encoding="utf-8")
    no_comments = re.sub(r"<!--.*?-->", "", raw, flags=re.DOTALL)
    si_split = re.split(r"\n(?:---\s*\n+)?(?=# Supplemental Information\b)", no_comments, maxsplit=1)
    main_doc = si_split[0]
    si_doc = si_split[1] if len(si_split) > 1 else ""

    m_title = re.search(r"^# (.+)$", main_doc, flags=re.MULTILINE)
    assert m_title is not None
    title = m_title.group(1).strip()
    assert 0 < len(title) <= 150, f"Title too long: {len(title)}"

    m_hl = re.search(r"## Highlights\s+(.*?)\n## In brief", main_doc, flags=re.DOTALL)
    assert m_hl is not None
    hls = [line[2:].strip() for line in m_hl.group(1).strip().splitlines() if line.startswith("- ")]
    assert len(hls) == 4
    for idx, h in enumerate(hls, 1):
        assert len(h) <= 85, f"Highlight {idx} > 85 chars ({len(h)})"

    m_ib = re.search(r"## In brief\s+(.*?)\n\*\[Graphical abstract placeholder\]\*", main_doc, flags=re.DOTALL)
    assert m_ib is not None
    ib_words = len(m_ib.group(1).strip().split())
    assert ib_words <= 50, f"In brief > 50 words ({ib_words})"

    m_sum = re.search(r"## Summary\s+(.*?)\n## Introduction", main_doc, flags=re.DOTALL)
    assert m_sum is not None
    summary = m_sum.group(1).strip()
    sum_words = len(summary.split())
    assert sum_words <= 150, f"Summary > 150 words ({sum_words})"
    assert not re.findall(r"\[\d+(?:[,\s–-]+\d+)*\]", summary), "Citations found in Summary"

    m_refs = re.search(r"## References\s+(.*)$", main_doc, flags=re.DOTALL)
    assert m_refs is not None
    body = main_doc[: m_refs.start()]
    ref_nums = [int(x) for x in re.findall(r"^(\d+)\.\s+", m_refs.group(1).strip(), flags=re.MULTILINE)]
    assert ref_nums == list(range(1, 35))

    seen: list[int] = []
    for grp in re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", body):
        for n in grp.split(","):
            val = int(n.strip())
            if val not in seen:
                seen.append(val)
    assert seen == list(range(1, 35)), f"Non-monotonic citations: {seen}"

    prohibited = [
        ("em dash", "—"),
        ("dollar sign", "$"),
        ("USD", "USD"),
        ("online", r"\bonline\b"),
        ("BioGRID", r"BioGRID"),
        ("Gene Ontology", r"Gene Ontology"),
    ]
    for label, pattern in prohibited:
        matches = (
            main_doc.count(pattern)
            if label in {"em dash", "dollar sign", "USD"}
            else len(re.findall(pattern, main_doc))
        )
        assert matches == 0, f"Found prohibited string {label}: {matches}"

    si_note = ""
    if si_doc:
        for req in [
            "Supplemental Note S1.",
            "Supplemental Note S2.",
            "Supplemental Note S3.",
            "Table S1.",
            "Table S2.",
            "Table S3.",
            "Table S4.",
            "Table S5.",
        ]:
            assert req in si_doc, f"Missing SI section in draft: {req}"
        si_outside_fences = re.sub(r"```.*?```", "", si_doc, flags=re.DOTALL)
        for label, pattern in prohibited:
            target = si_outside_fences if label == "em dash" else si_doc
            matches = (
                target.count(pattern)
                if label in {"em dash", "dollar sign", "USD"}
                else len(re.findall(pattern, target))
            )
            assert matches == 0, f"Found prohibited string in SI ({label}): {matches}"
        si_note = " + Supplemental Information (Notes S1-S3, Tables S1-S5)"

    print(
        f"[OK] Draft verified: Title {len(title)}c, 4 Highlights <= {max(len(h) for h in hls)}c, "
        f"In brief {ib_words}w, Summary {sum_words}w, Refs 1..34 monotonic, 0 prohibited strings{si_note}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", type=Path, default=DEFAULT_DRAFT)
    parser.add_argument("--tables-dir", type=Path, default=DEFAULT_TABLES_DIR)
    parser.add_argument("--no-write-tables", action="store_true")
    args = parser.parse_args()

    ds = load_dataset(ROOT, verify_hashes=True)
    verify_stats(ds)
    verify_draft(args.draft)
    if not args.no_write_tables:
        dest = write_supplemental_tables(ds, args.tables_dir)
        print(f"[OK] Wrote supplemental CSVs to {dest}")


if __name__ == "__main__":
    main()
