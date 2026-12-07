"""Shared data loader, cryptographic verifier, and statistical utilities for yggdrisil-paper."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

ARM_ORDER: list[tuple[str, str]] = [
    ("no_literature", "No literature"),
    ("precomputed_literature_report", "Precomputed Edison report"),
    ("live_literature_search", "Live literature search"),
]

METHOD_DISPLAY: dict[str, str] = {
    "randomized_block": "Random block (blind)",
    "greedy_block": "Greedy block (blind)",
    "minesweeper_blind": "Minesweeper (blind)",
    "minesweeper_m9_nonessential": "Minesweeper (M9-filtered)",
    "greedy_block_m9_nonessential": "Greedy block (M9-filtered)",
    "greedy_block_annotated_safe": "Greedy block (pathway-filtered)",
}

TABLE_S4_GROUPS: list[tuple[str, str]] = [
    ("Catabolic unneeded in M9", "catabolic"),
    ("Division and envelope", "division_envelope"),
    ("Ribosome and tRNA QC", "ribo_trna_qc"),
    ("Dominant isozymes", "dominant_isozymes"),
]

INFORMED_STOPPED_METHODS: tuple[str, ...] = (
    "minesweeper_blind",
    "minesweeper_m9_nonessential",
    "greedy_block_m9_nonessential",
    "greedy_block_annotated_safe",
)


def find_repo_root() -> Path:
    """Resolve yggdrisil-paper root from this module, cwd, or cwd.parent."""
    candidates = [
        Path(__file__).resolve().parent.parent,
        Path.cwd(),
        Path.cwd().parent,
    ]
    for path in candidates:
        if (path / "data" / "provenance" / "evaluated_runs.csv").exists():
            return path
    raise FileNotFoundError("Could not locate data/provenance/evaluated_runs.csv")


def compute_deletion_sha256(deleted_gene_ids: list[str]) -> str:
    """Canonical SHA-256 over sorted NC_000913.3 b-numbers serialized as compact JSON."""
    payload = json.dumps(sorted(deleted_gene_ids), separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


@dataclass
class PaperDataset:
    root: Path
    campaigns: pd.DataFrame
    runs: pd.DataFrame
    k12: pd.DataFrame
    genotypes: dict[str, dict[str, Any]]
    trajectories: pd.DataFrame
    size_windows: pd.DataFrame
    constants: dict[str, Any]
    vecoli_set: set[str]
    emine_set: set[str]
    iml_set: set[str]
    phase1_set: set[str]
    nuo_set: set[str]
    sym_to_b: dict[str, str]
    b_to_sym: dict[str, str]


def load_dataset(root: Path | None = None, verify_hashes: bool = True) -> PaperDataset:
    """Load all normalized provenance and source datasets and optionally verify SHA-256 digests."""
    repo = root or find_repo_root()
    data_dir = repo / "data"
    prov_dir = data_dir / "provenance"
    src_dir = data_dir / "source"

    campaigns = pd.read_csv(prov_dir / "campaigns.csv")
    runs = pd.read_csv(prov_dir / "evaluated_runs.csv")
    k12 = pd.read_csv(src_dir / "k12_gene_annotations.csv")
    trajectories = pd.read_csv(src_dir / "vecoli_trajectories.csv")
    size_windows = pd.read_csv(src_dir / "size_window_strata.csv")
    constants = json.loads((src_dir / "study_constants.json").read_text(encoding="utf-8"))

    genotypes: dict[str, dict[str, Any]] = {}
    with (src_dir / "genotypes.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            if verify_hashes:
                calc = compute_deletion_sha256(rec["deleted_gene_ids"])
                if calc != rec["deletion_set_sha256"]:
                    raise ValueError(f"SHA-256 mismatch for {rec['state_id']}: {calc} != {rec['deletion_set_sha256']}")
                if len(rec["deleted_gene_ids"]) != int(rec["deletions"]):
                    raise ValueError(f"Deletion count mismatch for {rec['state_id']}")
            genotypes[rec["state_id"]] = rec

    if verify_hashes:
        if runs["deletion_set_sha256"].isna().any():
            raise ValueError("Missing deletion_set_sha256 in evaluated_runs.csv")
        if not runs["deletion_set_sha256"].astype(str).str.fullmatch(r"[0-9a-f]{64}").all():
            raise ValueError("Invalid deletion_set_sha256 format in evaluated_runs.csv")
        for _, row in runs.iterrows():
            sid = str(row["state_id"])
            if sid in genotypes and str(row["deletion_set_sha256"]) != genotypes[sid]["deletion_set_sha256"]:
                raise ValueError(f"evaluated_runs hash mismatch for {row['run_id']}")

    return PaperDataset(
        root=repo,
        campaigns=campaigns,
        runs=runs,
        k12=k12,
        genotypes=genotypes,
        trajectories=trajectories,
        size_windows=size_windows,
        constants=constants,
        vecoli_set=set(k12.loc[k12["in_vecoli_1915"], "b_number"]),
        emine_set=set(k12.loc[k12["in_emine_1197"], "b_number"]),
        iml_set=set(k12.loc[k12["in_iml1515_1513"], "b_number"]),
        phase1_set=set(k12.loc[k12["in_phase1_start_1030"], "b_number"]),
        nuo_set=set(k12.loc[k12["symbol"].fillna("").str.startswith("nuo"), "b_number"]),
        sym_to_b=dict(zip(k12["symbol"], k12["b_number"])),
        b_to_sym=dict(zip(k12["b_number"], k12["symbol"])),
    )


def wilson_ci(successes: int, total: int, alpha: float = 0.05) -> tuple[float, float, float]:
    """Return (rate_pct, lower_pct, upper_pct) via two-sided Wilson score confidence interval."""
    z = float(stats.norm.ppf(1.0 - alpha / 2.0))
    p = successes / total
    denom = 1.0 + z * z / total
    center = (p + z * z / (2.0 * total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * total)) / total)) / denom
    return 100.0 * p, 100.0 * (center - half), 100.0 * (center + half)


def fisher_unconditional_power(
    n1: int, n2: int, p1: float, p2: float, alpha: float = 0.05
) -> float:
    """Exact unconditional Fisher's exact test power under independent binomial rates p1, p2."""
    power = 0.0
    for x1 in range(n1 + 1):
        prob1 = math.comb(n1, x1) * (p1**x1) * ((1.0 - p1) ** (n1 - x1))
        if prob1 == 0.0:
            continue
        for x2 in range(n2 + 1):
            prob2 = math.comb(n2, x2) * (p2**x2) * ((1.0 - p2) ** (n2 - x2))
            if prob2 == 0.0:
                continue
            if float(stats.fisher_exact([[x1, n1 - x1], [x2, n2 - x2]]).pvalue) <= alpha:
                power += prob1 * prob2
    return power


def mwu_mc_power(
    n1: int, n2: int, shift_d: float, n_trials: int = 50000, seed: int = 42
) -> float:
    """Monte Carlo Mann-Whitney U power using exact permutation critical rank sums."""
    rng = np.random.default_rng(seed)
    x = rng.normal(loc=shift_d, scale=1.0, size=(n_trials, n1))
    y = rng.normal(loc=0.0, scale=1.0, size=(n_trials, n2))
    combined = np.concatenate([x, y], axis=1)
    ranks = np.argsort(np.argsort(combined, axis=1), axis=1) + 1
    r1 = ranks[:, :n1].sum(axis=1)
    u = r1 - n1 * (n1 + 1) / 2.0

    ways: dict[int, dict[int, int]] = {0: {0: 1}}
    for r in range(1, n1 + n2 + 1):
        new_ways = {k: dict(v) for k, v in ways.items()}
        for k, sums in ways.items():
            if k < n1:
                dst = new_ways.setdefault(k + 1, {})
                for s, cnt in sums.items():
                    dst[s + r] = dst.get(s + r, 0) + cnt
        ways = new_ways
    total_comb = math.comb(n1 + n2, n1)
    u_pmf = {s - n1 * (n1 + 1) // 2: cnt / total_comb for s, cnt in ways[n1].items()}
    cum = 0.0
    crit = -1
    for u_val in range(n1 * n2 // 2 + 1):
        cum += u_pmf.get(u_val, 0.0)
        if 2.0 * cum <= 0.05:
            crit = u_val
    return float(np.mean((u <= crit) | (u >= n1 * n2 - crit)))


def build_supplemental_tables(
    ds: PaperDataset,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Compute Supplemental Tables S1-S4 dynamically from normalized provenance & source data."""
    runs = ds.runs

    # Table S1: 30 Phase 2 agent runs
    ag = runs[runs["cohort"] == "phase2_agent"].copy()
    arm_rank = {k: i for i, (k, _) in enumerate(ARM_ORDER)}
    ag["_arm_rank"] = ag["method"].map(arm_rank)
    ag["_batch_rank"] = ag["batch"].map({"orig5": 0, "exp5": 1})
    ag = ag.sort_values(["_arm_rank", "_batch_rank", "search_seed"]).drop(columns=["_arm_rank", "_batch_rank"])

    s1_rows = []
    for _, r in ag.iterrows():
        gset = set(ds.genotypes[r["state_id"]]["deleted_gene_ids"])
        dels = len(gset)
        v1915 = len(gset & ds.vecoli_set)
        em1197 = len(gset & ds.emine_set)
        s1_rows.append(
            {
                "configuration": r["method"],
                "search_seed": int(r["search_seed"]),
                "batch": r["batch"],
                "provider": r["provider"],
                "model_id": r["model_id"],
                "max_candidates": int(r["max_candidates"]),
                "realized_candidates": int(r["realized_candidates"]),
                "deleted_coding_genes": dels,
                "post_phase1_deletions": dels - 1030,
                "pct_k12_coding_deleted": f"{100.0 * dels / 4290.0:.2f}",
                "divs_s101": int(r["divs_s101"]),
                "divs_s211": int(r["divs_s211"]),
                "divs_s307": int(r["divs_s307"]),
                "mean_divisions": f"{float(r['mean_divisions']):.2f}",
                "survived_20_all_3_seeds": bool(r["survived_20"]),
                "solver_recovery_events": int(r["solver_recoveries"]),
                "vecoli_1915_deleted": v1915,
                "emine_1197_deleted": em1197,
                "unmodeled_k12_deleted": dels - v1915,
            }
        )
    df_s1 = pd.DataFrame(s1_rows)

    # Table S2: 14 baseline cohorts
    baseline_specs = [
        ("100_candidate_block", "randomized_block"),
        ("100_candidate_block", "greedy_block"),
        ("100_candidate_minesweeper", "minesweeper_blind"),
        ("100_candidate_minesweeper", "minesweeper_m9_nonessential"),
        ("stopped_le_1720", "randomized_block"),
        ("stopped_le_1720", "greedy_block"),
        ("stopped_le_1720", "minesweeper_blind"),
        ("stopped_le_1720", "minesweeper_m9_nonessential"),
        ("stopped_le_1720", "greedy_block_m9_nonessential"),
        ("stopped_le_1720", "greedy_block_annotated_safe"),
        ("unattended_no_ceiling", "minesweeper_blind"),
        ("unattended_no_ceiling", "minesweeper_m9_nonessential"),
        ("unattended_no_ceiling", "greedy_block_m9_nonessential"),
        ("unattended_no_ceiling", "greedy_block_annotated_safe"),
    ]
    s2_rows = []
    for cohort, mkey in baseline_specs:
        sub = runs[(runs["cohort"] == cohort) & (runs["method"] == mkey)]
        dels = sub["deleted_genes"].to_numpy(dtype=float)
        divs = sub["mean_divisions"].to_numpy(dtype=float)
        k_pass = int(sub["survived_20"].sum())
        k_unass = int(sub["unassisted_survived_20"].sum())
        _, lo, hi = wilson_ci(k_pass, len(sub))
        s2_rows.append(
            {
                "cohort": cohort,
                "method": METHOD_DISPLAY[mkey],
                "max_candidates": int(sub["max_candidates"].iloc[0]),
                "n_runs": len(sub),
                "mean_deleted_genes": f"{dels.mean():.1f}",
                "median_deleted_genes": f"{np.median(dels):.1f}",
                "min_deleted_genes": int(dels.min()),
                "max_deleted_genes": int(dels.max()),
                "mean_divisions": f"{divs.mean():.2f}",
                "runs_passing_20_divisions": k_pass,
                "unassisted_runs_passing_20": k_unass,
                "wilson_95_ci_pct": f"{lo:.1f}-{hi:.1f}",
            }
        )
    df_s2 = pd.DataFrame(s2_rows)

    # Table S3: 84-genome size-window panel
    s3_rows = []
    for _, r in ds.size_windows.iterrows():
        obs = int(r["n_observed"])
        p20 = int(r["n_passing_20"])
        s3_rows.append(
            {
                "method": r["method"],
                "max_candidates": int(r["max_candidates"]),
                "deletion_window": r["deletion_window"],
                "n_observed": obs,
                "n_passing_20": p20,
                "pct_passing_20": f"{100.0 * p20 / obs:.1f}" if obs > 0 else "",
                "mean_divisions": "" if pd.isna(r["mean_divisions"]) else f"{float(r['mean_divisions']):.4f}",
            }
        )
    df_s3 = pd.DataFrame(s3_rows)

    # Table S4: 28-gene mechanistic comparison panel (n=16 surviving Phase 2 agents vs n=18 failing Minesweeper/informed stopped baselines)
    surv_agents = runs[(runs["cohort"] == "phase2_agent") & (runs["survived_20"])]
    fail_stopped = runs[
        (runs["cohort"] == "stopped_le_1720")
        & (~runs["survived_20"])
        & (runs["method"].isin(INFORMED_STOPPED_METHODS))
    ]
    ag_sets = [set(ds.genotypes[sid]["deleted_gene_ids"]) for sid in surv_agents["state_id"]]
    bl_sets = [set(ds.genotypes[sid]["deleted_gene_ids"]) for sid in fail_stopped["state_id"]]
    n_ag, n_bl = len(ag_sets), len(bl_sets)

    panel_cfg = ds.constants["curated_mechanistic_panel_28"]
    s4_rows = []
    for cat_lbl, gkey in TABLE_S4_GROUPS:
        for sym in panel_cfg[gkey]["agents"].keys():
            bnum = ds.sym_to_b[sym]
            ag_cnt = sum(1 for gs in ag_sets if bnum in gs)
            bl_cnt = sum(1 for gs in bl_sets if bnum in gs)
            s4_rows.append(
                {
                    "category": cat_lbl,
                    "gene_symbol": sym,
                    f"surviving_phase2_agents_n{n_ag}_deleted": ag_cnt,
                    "surviving_phase2_agents_pct": f"{100.0 * ag_cnt / n_ag:.1f}",
                    f"failing_stopped_baselines_n{n_bl}_deleted": bl_cnt,
                    "failing_stopped_baselines_pct": f"{100.0 * bl_cnt / n_bl:.1f}",
                }
            )
    df_s4 = pd.DataFrame(s4_rows)
    return df_s1, df_s2, df_s3, df_s4


def write_supplemental_tables(ds: PaperDataset, out_dir: Path | None = None) -> Path:
    """Write Supplemental Tables S1-S4 CSVs to data/tables/."""
    dest = out_dir or (ds.root / "data" / "tables")
    dest.mkdir(parents=True, exist_ok=True)
    df_s1, df_s2, df_s3, df_s4 = build_supplemental_tables(ds)
    df_s1.to_csv(dest / "table_s1_phase2_agents.csv", index=False)
    df_s2.to_csv(dest / "table_s2_phase2_baselines.csv", index=False)
    df_s3.to_csv(dest / "table_s3_size_window_panel.csv", index=False)
    df_s4.to_csv(dest / "table_s4_mechanistic_gene_panels.csv", index=False)
    return dest
