#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "numpy>=1.26",
#   "pandas>=2.2",
#   "scipy>=1.13",
# ]
# ///
"""Verify cryptographic data lineage, recompute manuscript statistics, check Cell Systems rules, and export Tables S1-S4.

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
    assert ref_nums == list(range(1, 33))

    seen: list[int] = []
    for grp in re.findall(r"\[(\d+(?:\s*,\s*\d+)*)\]", body):
        for n in grp.split(","):
            val = int(n.strip())
            if val not in seen:
                seen.append(val)
    assert seen == list(range(1, 33)), f"Non-monotonic citations: {seen}"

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
        si_note = " + Supplemental Information (Notes S1-S3, Tables S1-S4)"

    print(
        f"[OK] Draft verified: Title {len(title)}c, 4 Highlights <= {max(len(h) for h in hls)}c, "
        f"In brief {ib_words}w, Summary {sum_words}w, Refs 1..32 monotonic, 0 prohibited strings{si_note}"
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
